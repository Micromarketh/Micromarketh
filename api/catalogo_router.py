# CAPA API — Precios, IVA y códigos de barras (HU-007)
# Solo llama al servicio y arma la respuesta con el contrato estándar.

from typing import Optional
from fastapi import APIRouter, Depends, Query
from domain.precio import ActualizarTarifaRequest, AsignarCodigoRequest, PrecioResponse, CambioTarifa
from repository.product_repo import producto_repository
from repository.precio_repo import precio_repository
from service.precio_service import (PrecioService, PrecioNoEncontrado, SinPermisoTarifas,
                                    CodigoEnConflicto)
from service.auth_service import ServicioNoDisponible, TokenInvalido
from api.auth_router import Respuesta, error, obtener_token, service as auth_service

router = APIRouter(prefix="/api/v1/catalogo", tags=["Catálogo · Precios e IVA"])
service = PrecioService(productos=producto_repository, precios=precio_repository)

ERRORES = {
    ValueError: 400, TokenInvalido: 401, SinPermisoTarifas: 403,
    PrecioNoEncontrado: 404, CodigoEnConflicto: 409, ServicioNoDisponible: 503,
}


def payload_del_token(token: Optional[str]) -> dict:
    if not token:
        raise TokenInvalido("Debe enviar el token")
    return auth_service.validar_token(token)


@router.get("/consultar-precio-por-codigo-de-barras", response_model=Respuesta[PrecioResponse],
            summary="Consultar precio e IVA por código de barras")
def consultar_precio(codigo: str = Query(..., examples=["7702511000014"])):
    try:
        return Respuesta(mensaje="Consulta de precio exitosa",
                         datos=service.consultar_por_codigo(codigo))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.put("/actualizar-tarifa-de-producto", response_model=Respuesta[PrecioResponse],
            summary="Actualizar tarifa de producto (Administrador)")
def actualizar_tarifa(datos: ActualizarTarifaRequest,
                      token: Optional[str] = Depends(obtener_token)):
    try:
        p = payload_del_token(token)
        return Respuesta(mensaje="Tarifa actualizada correctamente",
                         datos=service.actualizar_tarifa(datos, p["rol"], p["usuario"]))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/asignar-codigo-de-barras", response_model=Respuesta[PrecioResponse],
             summary="Asignar código de barras (Administrador)")
def asignar_codigo(datos: AsignarCodigoRequest, token: Optional[str] = Depends(obtener_token)):
    try:
        rol = payload_del_token(token)["rol"]
        return Respuesta(mensaje="Código de barras asignado correctamente",
                         datos=service.asignar_codigo(datos, rol))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/consultar-historial-de-precios", response_model=Respuesta[list[CambioTarifa]],
            summary="Consultar historial de cambios de tarifa")
def historial(productoId: int = Query(..., examples=[1])):
    try:
        return Respuesta(mensaje="Historial consultado correctamente",
                         datos=service.historial(productoId))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))