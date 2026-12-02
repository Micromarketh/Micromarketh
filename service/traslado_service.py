# CAPA SERVICIO — solicitar, despachar, recibir, cancelar y reasignar traslados (HU-018)

from typing import Optional
from domain.traslado import (Traslado, TrasladoCreate, TrasladoResponse, TrasladoDetalle,
                             EventoTraslado, SOLICITADO, EN_TRANSITO, RECIBIDO, CANCELADO)
from repository.traslado_repo import traslado_repository
from repository.lote_repo import lote_repository
from repository.sede_repo import sede_repository


class NoEncontrado(Exception):
    pass


class Conflicto(Exception):
    pass


class TrasladoService:

    def __init__(self, repo=traslado_repository, lotes=lote_repository, sedes=sede_repository):
        self.repo = repo
        self.lotes = lotes
        self.sedes = sedes

    # ── Validaciones comunes ────────────────────────────────
    def _validar_sede(self, sede_id: str, rol: str):
        sede = self.sedes.obtener_por_id(sede_id)
        if not sede or not sede.esta_activa():
            raise ValueError(f"La sede de {rol} no está activa")

    def _obtener(self, traslado_id: Optional[str]) -> Traslado:
        if not traslado_id:
            raise ValueError("El parámetro trasladoId es obligatorio")
        t = self.repo.obtener_por_id(traslado_id)
        if not t:
            raise NoEncontrado("El traslado no existe")
        return t

    def _disponible(self, producto_id: int, sede_id: str) -> int:
        en_lotes = sum(l.cantidad for l in self.lotes.por_producto(producto_id, sede_id))
        return en_lotes - self.repo.reservado(producto_id, sede_id)

    # ── Solicitar traslado (reserva stock en origen) ────────
    def solicitar(self, datos: TrasladoCreate) -> TrasladoResponse:
        self.repo.verificar_conexion()
        if datos.sedeOrigenId == datos.sedeDestinoId:
            raise ValueError("La sede de origen y la de destino deben ser distintas")
        self._validar_sede(datos.sedeOrigenId, "origen")
        self._validar_sede(datos.sedeDestinoId, "destino")
        if not datos.items:
            raise ValueError("El traslado debe tener al menos un ítem")

        items: dict[int, int] = {}
        for item in datos.items:
            if item.cantidad <= 0:
                raise ValueError("La cantidad de cada ítem debe ser mayor que cero")
            items[item.productoId] = items.get(item.productoId, 0) + item.cantidad

        for producto_id, cantidad in items.items():
            if self._disponible(producto_id, datos.sedeOrigenId) < cantidad:
                raise Conflicto(f"Stock insuficiente en la sede de origen para el producto {producto_id}")

        t = self.repo.guardar(Traslado(self.repo.siguiente_id(), datos.sedeOrigenId,
                                       datos.sedeDestinoId, items))
        return self._a_response(t)

    # ── Despachar: SOLICITADO → EN TRÁNSITO ─────────────────
    def despachar(self, traslado_id: Optional[str]) -> TrasladoResponse:
        self.repo.verificar_conexion()
        t = self._obtener(traslado_id)
        if t.estado != SOLICITADO:
            raise Conflicto("Solo se puede despachar un traslado SOLICITADO")
        t.cambiar_estado(EN_TRANSITO)
        return self._a_response(t)

    # ── Confirmar recepción: EN TRÁNSITO → RECIBIDO ─────────
    def confirmar_recepcion(self, traslado_id: Optional[str]) -> TrasladoResponse:
        self.repo.verificar_conexion()
        t = self._obtener(traslado_id)
        if t.estado != EN_TRANSITO:
            raise Conflicto("Solo se puede recibir un traslado EN TRÁNSITO")
        t.cambiar_estado(RECIBIDO)
        return self._a_response(t)

    # ── Cancelar: solo en SOLICITADO (libera la reserva) ────
    def cancelar(self, traslado_id: Optional[str]) -> TrasladoResponse:
        self.repo.verificar_conexion()
        t = self._obtener(traslado_id)
        if t.estado == EN_TRANSITO:
            raise Conflicto("Un traslado en tránsito no puede cancelarse")
        if t.estado != SOLICITADO:
            raise Conflicto(f"Un traslado {t.estado} no puede cancelarse")
        t.cambiar_estado(CANCELADO)
        return self._a_response(t)

    # ── Reasignar a otra sede: solo en SOLICITADO ───────────
    def reasignar(self, traslado_id: Optional[str], nuevo_destino: Optional[str]) -> TrasladoResponse:
        self.repo.verificar_conexion()
        t = self._obtener(traslado_id)
        if t.estado != SOLICITADO:
            raise Conflicto("Solo se puede reasignar un traslado SOLICITADO")
        if not nuevo_destino:
            raise ValueError("El parámetro nuevaSedeDestinoId es obligatorio")
        if nuevo_destino == t.origen:
            raise ValueError("La sede de origen y la de destino deben ser distintas")
        self._validar_sede(nuevo_destino, "destino")
        t.destino = nuevo_destino
        t.cambiar_estado(f"{SOLICITADO} (reasignado a {nuevo_destino})")
        t.estado = SOLICITADO
        return self._a_response(t)

    # ── Historial con trazabilidad ──────────────────────────
    def historial(self, sede_id: Optional[str] = None) -> list[TrasladoDetalle]:
        self.repo.verificar_conexion()
        return [TrasladoDetalle(**self._a_response(t).model_dump(),
                                trazabilidad=[EventoTraslado(estado=e, fecha=f)
                                              for e, f in t.trazabilidad])
                for t in self.repo.todos(sede_id)]

    def _a_response(self, t: Traslado) -> TrasladoResponse:
        return TrasladoResponse(trasladoId=t.id, origen=t.origen, destino=t.destino,
                                items=len(t.items), estado=t.estado)


# Instancia única compartida
traslado_service = TrasladoService()