# CAPA SERVICIO — lotes, vencimientos y FEFO (HU-016)
# No importa nada de FastAPI.

from datetime import date
from typing import Optional
from domain.lote import (LoteCreate, DescontarFefoRequest, LoteResponse, AlertaVencimiento,
                         LoteAfectado, DescuentoFefo, asignar_fefo)
from repository.lote_repo import LoteRepository
from repository.product_repo import ProductoRepository
from service.auth_service import ServicioNoDisponible


class LoteNoEncontrado(Exception):
    """El lote no existe (404)."""


class LoteEnConflicto(Exception):
    """Choca con una regla del negocio (409)."""


class DatosNoProcesables(Exception):
    """Datos válidos en forma pero no aceptables para el negocio (422)."""


class LoteService:

    def __init__(self, lotes: LoteRepository, productos: ProductoRepository):
        # Inyección de dependencias
        self.lotes = lotes
        self.productos = productos

    # ── Ayudantes ─────────────────────────────────────────────
    def _conexion(self):
        try:
            self.lotes.verificar_conexion()
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

    def _producto_activo(self, producto_id_txt: str) -> int:
        try:
            numero = int(str(producto_id_txt).upper().replace("PRD-", ""))
        except ValueError:
            raise ValueError("El productoId debe tener el formato PRD-00000")
        p = self.productos.obtener_por_id(numero)
        if not p or not p.esta_activo():   # valida con Catálogo (HU-037)
            raise DatosNoProcesables("El producto no existe o no está activo")
        return numero

    # ── FUN-55: registrar lote ────────────────────────────────
    def registrar(self, datos: LoteCreate) -> LoteResponse:
        self._conexion()
        numero = self._producto_activo(datos.productoId)
        if datos.fechaVencimiento <= date.today():
            raise DatosNoProcesables("La fecha de vencimiento debe ser posterior a la fecha actual")
        lote = self.lotes.crear(numero, datos.sedeId, datos.numeroLote,
                                datos.cantidad, datos.fechaVencimiento)
        return LoteResponse(**lote.to_response())

    # ── FUN-56: alertas de vencimiento ordenadas por fecha ────
    def alertas(self, dias: int) -> list[AlertaVencimiento]:
        self._conexion()
        hoy = date.today()
        proximos = [l for l in self.lotes.todos()
                    if l.estado == "ACTIVO" and l.dias_para_vencer(hoy) <= dias]
        proximos.sort(key=lambda l: l.fecha_vencimiento)
        return [AlertaVencimiento(**l.to_response(), diasParaVencer=l.dias_para_vencer(hoy))
                for l in proximos]

    # ── FUN-57: descontar stock por venta con FEFO (RN-01) ────
    def descontar_fefo(self, datos: DescontarFefoRequest) -> DescuentoFefo:
        self._conexion()
        numero = self._producto_activo(datos.productoId)
        lotes = self.lotes.por_producto(numero, datos.sedeId)
        try:
            asignacion = asignar_fefo(lotes, datos.cantidad)   # regla en el dominio
        except LookupError as e:
            raise LoteEnConflicto(str(e))
        afectados = []
        for lote, unidades in asignacion:
            lote.descontar(unidades)
            afectados.append(LoteAfectado(loteId=lote.id, numeroLote=lote.numero,
                                          fechaVencimiento=lote.fecha_vencimiento,
                                          cantidadDescontada=unidades))
        return DescuentoFefo(productoId=f"PRD-{numero:05d}", sedeId=datos.sedeId,
                             cantidadTotal=datos.cantidad, lotesAfectados=afectados)

    # ── FUN-58: dar de baja un lote vencido (RN-02) ───────────
    def dar_de_baja(self, lote_id: str) -> LoteResponse:
        self._conexion()
        lote = self.lotes.obtener_por_id(lote_id)
        if not lote:
            raise LoteNoEncontrado("El lote no existe")
        try:
            lote.dar_de_baja()   # regla en el dominio
        except PermissionError as e:
            raise LoteEnConflicto(str(e))
        return LoteResponse(**lote.to_response())

    # ── FUN-59: consultar lotes por producto ──────────────────
    def por_producto(self, producto_id_txt: str, sede_id: Optional[str]) -> list[LoteResponse]:
        self._conexion()
        numero = self._producto_activo(producto_id_txt)
        lotes = sorted(self.lotes.por_producto(numero, sede_id), key=lambda l: l.fecha_vencimiento)
        return [LoteResponse(**l.to_response()) for l in lotes]