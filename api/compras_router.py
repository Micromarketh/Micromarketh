# CAPA API — Órdenes de entrada por factura (HU-021)

from typing import Optional
from fastapi import APIRouter, Query
from api.auth_router import Respuesta, error
from domain.compra import OrdenEntradaRegistro, OrdenEntradaResponse, OrdenEntradaHistorial
from service.compra_service import compra_service, NoEncontrado, Conflicto

router = APIRouter(prefix="/api/v1/compras", tags=["Compras · Órdenes de entrada"])

ERRORES = {ValueError: 422, NoEncontrado: 404, Conflicto: 409}
MSG_503 = "El servicio no está disponible en este momento. Intente más tarde"


@router.post("/registrar-orden-de-entrada", status_code=201,
             response_model=Respuesta[OrdenEntradaResponse],
             summary="Registrar una orden de entrada por factura",
             description="El Bodeguero registra proveedor, factura, sede e ítems. "
                         "Se crean los lotes en Inventario y la orden queda REGISTRADA.")
def registrar_orden(datos: OrdenEntradaRegistro):
    try:
        orden = compra_service.registrar(datos)
        return Respuesta(codigo=201, mensaje="Orden de entrada registrada", datos=orden)
    except ConnectionError:
        return error(503, MSG_503)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/consultar-historial-de-entradas",
            response_model=Respuesta[list[OrdenEntradaHistorial]],
            summary="Consultar el historial de órdenes de entrada")
def consultar_historial(proveedorNit: Optional[str] = Query(None, examples=["900123456-7"])):
    try:
        datos = compra_service.historial(proveedorNit)
        return Respuesta(mensaje="Historial de órdenes de entrada", datos=datos)
    except ConnectionError:
        return error(503, MSG_503)


@router.delete("/anular-orden-de-entrada",
               response_model=Respuesta[OrdenEntradaResponse],
               summary="Anular una orden de entrada",
               description="Solo se anula si sus unidades no se han vendido ni trasladado (RN-09).")
def anular_orden(ordenEntradaId: Optional[str] = Query(None, examples=["OE-2026-0900"])):
    try:
        orden = compra_service.anular(ordenEntradaId)
        return Respuesta(mensaje="Orden de entrada anulada", datos=orden)
    except ConnectionError:
        return error(503, MSG_503)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))