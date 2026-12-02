# CAPA API — Lotes, vencimientos y FEFO (HU-016)
# Solo llama al servicio y arma la respuesta con el contrato estándar.

from typing import Optional
from fastapi import APIRouter, Query, status
from domain.lote import (LoteCreate, DescontarFefoRequest, LoteResponse,
                         AlertaVencimiento, DescuentoFefo)
from repository.lote_repo import lote_repository
from repository.product_repo import producto_repository
from service.lote_service import (LoteService, LoteNoEncontrado, LoteEnConflicto,
                                  DatosNoProcesables)
from service.auth_service import ServicioNoDisponible
from api.auth_router import Respuesta, error

router = APIRouter(prefix="/api/v1/inventario", tags=["Inventario · Lotes y vencimientos"])
service = LoteService(lotes=lote_repository, productos=producto_repository)

ERRORES = {
    ValueError: 400, LoteNoEncontrado: 404, LoteEnConflicto: 409,
    DatosNoProcesables: 422, ServicioNoDisponible: 503,
}


@router.post("/registrar-lote-de-vencimiento", response_model=Respuesta[LoteResponse],
             status_code=status.HTTP_201_CREATED, summary="Registrar lote con fecha de vencimiento")
def registrar_lote(datos: LoteCreate):
    try:
        return Respuesta(codigo=201, mensaje="Lote registrado correctamente",
                         datos=service.registrar(datos))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/alertar-vencimiento-fefo", response_model=Respuesta[list[AlertaVencimiento]],
            summary="Alertas de lotes próximos a vencer (ordenadas por fecha)")
def alertas(dias: int = Query(30, ge=0, description="Días hacia adelante")):
    try:
        return Respuesta(mensaje="Alertas de vencimiento consultadas correctamente",
                         datos=service.alertas(dias))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/descontar-stock-por-venta-fefo", response_model=Respuesta[DescuentoFefo],
             summary="Descontar stock por venta aplicando FEFO (RN-01)")
def descontar_fefo(datos: DescontarFefoRequest):
    try:
        return Respuesta(mensaje="Stock descontado correctamente con FEFO",
                         datos=service.descontar_fefo(datos))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.delete("/inactivar-lote-vencido", response_model=Respuesta[LoteResponse],
               summary="Dar de baja un lote vencido como merma (RN-02)")
def dar_de_baja(loteId: str = Query(..., examples=["LOT-00003"])):
    try:
        return Respuesta(mensaje="Lote dado de baja como merma",
                         datos=service.dar_de_baja(loteId))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/consultar-lotes-por-producto", response_model=Respuesta[list[LoteResponse]],
            summary="Consultar lotes por producto")
def lotes_por_producto(productoId: str = Query(..., examples=["PRD-00001"]),
                       sedeId: Optional[str] = Query(None, examples=["SED-01"])):
    try:
        return Respuesta(mensaje="Lotes consultados correctamente",
                         datos=service.por_producto(productoId, sedeId))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))
    

# ── HU-015: Stock por sede, consolidado y stock mínimo ────────
from domain.lote import StockSede, StockConsolidado, ProductoBajoMinimo
from repository.reserva_repo import reserva_repository
from repository.sede_repo import sede_repository
from service.stock_service import StockService, ProductoInexistente

stock_service = StockService(lotes=lote_repository, reservas=reserva_repository,
                             productos=producto_repository, sedes=sede_repository)

ERRORES_STOCK = {ValueError: 400, ProductoInexistente: 404, ServicioNoDisponible: 503}


@router.get("/consultar-stock-por-sede", response_model=Respuesta[StockSede],
            summary="Consultar el stock de un producto en una sede")
def stock_por_sede(productoId: Optional[str] = Query(None, examples=["PRD-00001"]),
                   sedeId: Optional[str] = Query(None, examples=["SED-01"])):
    try:
        return Respuesta(mensaje="Consulta de stock exitosa",
                         datos=stock_service.por_sede(productoId, sedeId))
    except tuple(ERRORES_STOCK) as e:
        return error(ERRORES_STOCK[type(e)], str(e))


@router.get("/consultar-stock-consolidado", response_model=Respuesta[StockConsolidado],
            summary="Consultar el stock consolidado de la cadena (solo sedes activas)")
def stock_consolidado(productoId: Optional[str] = Query(None, examples=["PRD-00001"])):
    try:
        return Respuesta(mensaje="Consulta de stock consolidado exitosa",
                         datos=stock_service.consolidado(productoId))
    except tuple(ERRORES_STOCK) as e:
        return error(ERRORES_STOCK[type(e)], str(e))


@router.get("/reportar-stock-minimo", response_model=Respuesta[list[ProductoBajoMinimo]],
            summary="Reportar productos bajo stock mínimo")
def stock_minimo():
    try:
        return Respuesta(mensaje="Reporte de stock mínimo generado",
                         datos=stock_service.bajo_minimo())
    except tuple(ERRORES_STOCK) as e:
        return error(ERRORES_STOCK[type(e)], str(e))
    

# ── HU-019: Alertas de stock mínimo y vencimiento ─────────────
from fastapi import Depends
from domain.lote import AlertasSede
from service.alerta_service import AlertaService, SedeInexistente
from service.auth_service import TokenInvalido
from api.auth_router import obtener_token, service as auth_service

alerta_service = AlertaService(lotes=lote_repository, reservas=reserva_repository,
                               productos=producto_repository, sedes=sede_repository)

ERRORES_ALERTA = {ValueError: 400, SedeInexistente: 404, ServicioNoDisponible: 503}


@router.get("/alertas", response_model=Respuesta[AlertasSede],
            summary="Consultar alertas de stock mínimo y vencimiento de una sede")
def alertas_sede(sedeId: Optional[str] = Query(None, examples=["SED-01"]),
                 token: Optional[str] = Depends(obtener_token)):
    # Requiere un token válido
    try:
        if not token:
            raise TokenInvalido("Token inválido o ausente")
        auth_service.validar_token(token)
    except TokenInvalido:
        return error(401, "Token inválido o ausente")
    try:
        return Respuesta(mensaje="Consulta de alertas exitosa",
                         datos=alerta_service.alertas(sedeId))
    except tuple(ERRORES_ALERTA) as e:
        return error(ERRORES_ALERTA[type(e)], str(e))