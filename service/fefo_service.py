# CAPA SERVICIO — descontar stock con FEFO al confirmar una venta (HU-032)
# RN-01: FEFO estricto · RN-02: no se usan lotes vencidos · todo o nada

from datetime import date
from domain.lote import VentaDescuento, DescuentoFefo, LoteAfectado
from repository.lote_repo import lote_repository


class FefoService:

    def __init__(self, repo=lote_repository):
        self.repo = repo

    def _lotes_vigentes(self, producto_id: int, sede_id: str):
        hoy = date.today()
        vigentes = [l for l in self.repo.por_producto(producto_id, sede_id)
                    if l.cantidad > 0 and l.fecha_vencimiento > hoy]      # RN-02
        return sorted(vigentes, key=lambda l: l.fecha_vencimiento)       # RN-01

    def descontar(self, venta: VentaDescuento) -> DescuentoFefo:
        if not venta.items:
            raise ValueError("La venta debe tener al menos un ítem")
        self.repo.verificar_conexion()

        # 1. Planear el descuento de TODOS los ítems antes de tocar nada
        plan = []
        for item in venta.items:
            if item.cantidad <= 0:
                raise ValueError("La cantidad de cada ítem debe ser mayor que cero")
            pendiente = item.cantidad
            for lote in self._lotes_vigentes(item.productoId, venta.sedeId):
                if pendiente == 0:
                    break
                toma = min(lote.cantidad, pendiente)
                plan.append((lote, toma))
                pendiente -= toma
            if pendiente > 0:
                raise ValueError("Stock vigente insuficiente")   # no se descuenta nada

        # 2. Aplicar el descuento (todo o nada)
        afectados = []
        for lote, toma in plan:
            lote.cantidad -= toma
            afectados.append(LoteAfectado(loteId=lote.id, cantidad=toma))

        return DescuentoFefo(ventaId=venta.ventaId, lotesAfectados=afectados,
                             estado="DESCONTADO")


# Instancia única compartida
fefo_service = FefoService()