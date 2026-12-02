# CAPA SERVICIO — factura electrónica y comprobante de devolución (HU-012)

from domain.factura import (Factura, FacturaResponse, DevolucionResponse,
                            FacturaCreate, DevolucionCreate, EMITIDA)
from domain.venta import CONFIRMADA
from repository.factura_repo import factura_repository, proveedor_facturacion
from repository.venta_repo import venta_repository
from service.turno_service import NoEncontrado, Conflicto


class ProveedorNoDisponible(Exception):     # 503
    pass


class FacturaService:

    def __init__(self, repo=factura_repository, ventas=venta_repository,
                 proveedor=proveedor_facturacion):
        self.repo = repo
        self.ventas = ventas
        self.proveedor = proveedor

    def _venta(self, venta_id: str):
        self.repo.verificar_conexion()
        venta = self.ventas.obtener(venta_id)
        if not venta:
            raise NoEncontrado("La venta no existe")
        return venta

    # ── Generar factura electrónica ─────────────────────────
    def generar(self, datos: FacturaCreate) -> FacturaResponse:
        venta = self._venta(datos.ventaId)
        if venta.estado != CONFIRMADA:
            raise Conflicto("Solo se factura una venta CONFIRMADA")

        factura = self.repo.por_venta(venta.id)
        if factura and factura.estado == EMITIDA:
            raise Conflicto("La venta ya tiene una factura emitida")
        if not factura:                                   # si quedó PENDIENTE, se reintenta
            factura = self.repo.guardar(Factura(self.repo.siguiente_factura_id(venta.sede_id),
                                                venta.id, venta.total()))

        cufe = self.proveedor.enviar(factura)
        if not cufe:
            raise ProveedorNoDisponible(
                "No fue posible emitir la factura; quedó pendiente de reintento")
        factura.emitir(cufe)
        return self._a_response(factura)

    # ── Comprobante de devolución en caja ───────────────────
    def devolver(self, datos: DevolucionCreate) -> DevolucionResponse:
        venta = self._venta(datos.ventaId)
        factura = self.repo.por_venta(venta.id)
        if not factura or factura.estado != EMITIDA:
            raise Conflicto("La venta no tiene una factura emitida")

        item = next((i for i in venta.items if i[0] == datos.productoId), None)
        if not item:
            raise ValueError("El producto no hace parte de la venta")
        disponible = item[1] - self.repo.devuelto(venta.id, datos.productoId)
        if datos.cantidad <= 0 or datos.cantidad > disponible:
            raise ValueError("La cantidad a devolver no es válida")

        d = self.repo.guardar_devolucion(venta.id, factura.id, datos.productoId,
                                         datos.cantidad, datos.cantidad * item[2])
        return DevolucionResponse(comprobanteId=d.id, ventaId=d.venta_id, facturaId=d.factura_id,
                                  productoId=d.producto_id, cantidad=d.cantidad, valor=d.valor)

    def _a_response(self, f: Factura) -> FacturaResponse:
        return FacturaResponse(facturaId=f.id, ventaId=f.venta_id, cufe=f.cufe,
                               total=f.total, estado=f.estado)


# Instancia única compartida
factura_service = FacturaService()
