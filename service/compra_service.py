# CAPA SERVICIO — registrar, consultar y anular órdenes de entrada (HU-021)

from datetime import date
from typing import Optional
from domain.compra import (OrdenEntrada, OrdenEntradaRegistro,
                           OrdenEntradaResponse, OrdenEntradaHistorial)
from domain.lote import OrdenEntradaCreate
from repository.compra_repo import compra_repository
from repository.lote_repo import lote_repository
from repository.sede_repo import sede_repository
from service.entrada_service import entrada_service


class NoEncontrado(Exception):
    pass


class Conflicto(Exception):
    pass


class CompraService:

    def __init__(self, repo=compra_repository, lotes=lote_repository,
                 entradas=entrada_service, sedes=sede_repository):
        self.repo = repo
        self.lotes = lotes
        self.entradas = entradas
        self.sedes = sedes

    # ── Registrar orden de entrada por factura ──────────────
    def registrar(self, datos: OrdenEntradaRegistro) -> OrdenEntradaResponse:
        self.repo.verificar_conexion()

        proveedor = self.repo.obtener_proveedor(datos.proveedorNit)
        if not proveedor:
            raise NoEncontrado("El proveedor no existe")
        if not proveedor.esta_activo():
            raise Conflicto("El proveedor no está activo")
        if self.repo.factura_registrada(datos.proveedorNit, datos.factura):
            raise Conflicto("La factura ya fue registrada para este proveedor")

        # Validar la sede con MOD-01
        sede = self.sedes.obtener_por_id(datos.sedeId)
        if not sede or not sede.esta_activa():
            raise NoEncontrado("La sede no existe o no está activa")

        # Pedir a MOD-04 que cree los lotes (HU-041)
        orden_id = self.repo.siguiente_id()
        resultado = self.entradas.crear_lotes_entrada(
            OrdenEntradaCreate(ordenEntradaId=orden_id, sedeId=datos.sedeId, items=datos.items))

        lotes = {lote_id: item.cantidad
                 for lote_id, item in zip(resultado.lotesCreados, datos.items)}
        orden = self.repo.guardar(OrdenEntrada(orden_id, datos.proveedorNit, datos.factura,
                                               datos.sedeId, lotes, date.today()))
        return self._a_response(orden)

    # ── Consultar historial ─────────────────────────────────
    def historial(self, nit: Optional[str] = None) -> list[OrdenEntradaHistorial]:
        self.repo.verificar_conexion()
        return [OrdenEntradaHistorial(**self._a_response(o).model_dump(),
                                      sedeId=o.sede_id, fecha=o.fecha)
                for o in self.repo.historial(nit)]

    # ── Anular orden (RN-09) ────────────────────────────────
    def anular(self, orden_id: Optional[str]) -> OrdenEntradaResponse:
        self.repo.verificar_conexion()
        if not orden_id:
            raise ValueError("El parámetro ordenEntradaId es obligatorio")

        orden = self.repo.obtener_orden(orden_id)
        if not orden:
            raise NoEncontrado("La orden de entrada no existe")
        if orden.estado == "ANULADA":
            raise Conflicto("La orden de entrada ya está anulada")

        # Si algún lote tiene menos unidades que las recibidas, se vendió o trasladó
        for lote_id, recibido in orden.lotes.items():
            lote = self.lotes.obtener_por_id(lote_id)
            if lote is None or lote.cantidad < recibido:
                raise Conflicto("La orden tiene unidades vendidas o trasladadas y no puede anularse")

        for lote_id in orden.lotes:
            self.lotes.obtener_por_id(lote_id).cantidad = 0
        orden.estado = "ANULADA"
        return self._a_response(orden)

    def _a_response(self, o: OrdenEntrada) -> OrdenEntradaResponse:
        return OrdenEntradaResponse(ordenEntradaId=o.id, proveedorNit=o.proveedor_nit,
                                    factura=o.factura, lotesCreados=len(o.lotes),
                                    estado=o.estado)


# Instancia única compartida
compra_service = CompraService()
