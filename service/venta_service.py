# CAPA SERVICIO — confirmar, consultar y anular ventas en caja (HU-010)

from domain.venta import Venta, VentaResponse, ABIERTA, CONFIRMADA, ANULADA
from domain.lote import VentaDescuento, ItemVenta
from repository.venta_repo import venta_repository
from repository.caja_repo import caja_repository
from repository.turno_repo import turno_repository
from repository.lote_repo import lote_repository
from service.fefo_service import fefo_service
from service.turno_service import NoEncontrado, Conflicto, Prohibido

ROLES_SUPERVISOR = ("SUPERVISOR", "ADMINISTRADOR")


class VentaService:

    def __init__(self, repo=venta_repository, cajas=caja_repository, turnos=turno_repository,
                 lotes=lote_repository, fefo=fefo_service):
        self.repo = repo
        self.cajas = cajas
        self.turnos = turnos
        self.lotes = lotes
        self.fefo = fefo

    def _obtener(self, venta_id: str) -> Venta:
        self.repo.verificar_conexion()
        if not venta_id:
            raise ValueError("El parámetro ventaId es obligatorio")
        venta = self.repo.obtener(venta_id)
        if not venta:
            raise NoEncontrado("La venta no existe")
        return venta

    # ── Consultar ───────────────────────────────────────────
    def consultar(self, venta_id: str) -> VentaResponse:
        return self._a_response(self._obtener(venta_id))

    # ── Confirmar (descuenta stock con FEFO) ────────────────
    def confirmar(self, venta_id: str) -> VentaResponse:
        venta = self._obtener(venta_id)
        if venta.estado != ABIERTA:
            raise Conflicto(f"La venta ya está {venta.estado}")

        # RN-04: solo en una caja activa con turno ABIERTO
        caja = self.cajas.obtener_por_id(venta.caja_id)
        if not caja or not caja.esta_activa():
            raise ValueError("La caja de la venta no está activa")
        if not (caja.turno_abierto or self.turnos.turno_abierto(caja.id)):
            raise Conflicto("La caja no tiene un turno abierto")

        if not venta.pago_cubre_total():
            raise ValueError("El pago registrado no cubre el total de la venta")

        # RN-01: descontar con FEFO (todo o nada)
        try:
            resultado = self.fefo.descontar(VentaDescuento(
                ventaId=venta.id, sedeId=venta.sede_id,
                items=[ItemVenta(productoId=p, cantidad=c) for p, c, _ in venta.items]))
        except ValueError as e:
            if "insuficiente" in str(e):
                raise ValueError("Stock vigente insuficiente para confirmar la venta")
            raise

        venta.lotes_afectados = [(l.loteId, l.cantidad) for l in resultado.lotesAfectados]
        venta.estado = CONFIRMADA
        return self._a_response(venta)

    # ── Anular (solo Supervisor, restituye el stock) ────────
    def anular(self, venta_id: str, rol: str) -> VentaResponse:
        if rol not in ROLES_SUPERVISOR:
            raise Prohibido("Solo un supervisor puede anular una venta")
        venta = self._obtener(venta_id)
        if venta.estado != CONFIRMADA:
            raise Conflicto("Solo se puede anular una venta CONFIRMADA")
        for lote_id, cantidad in venta.lotes_afectados:
            self.lotes.obtener_por_id(lote_id).cantidad += cantidad
        venta.estado = ANULADA
        return self._a_response(venta)

    def _a_response(self, v: Venta) -> VentaResponse:
        return VentaResponse(ventaId=v.id, sedeId=v.sede_id, total=v.total(), estado=v.estado)


# Instancia única compartida
venta_service = VentaService()
