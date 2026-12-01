# CAPA API — Sedes (HU-001) y Cajas POS (HU-002)
# Solo llama al servicio y arma la respuesta con el contrato estándar.

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from domain.sede import SedeCreate, SedeResponse
from domain.caja import CajaCreate, CajaResponse
from repository.sede_repo import sede_repository
from repository.caja_repo import caja_repository
from service.sede_service import SedeService, SedeNoEncontrada, SedeEnConflicto, SinPermiso
from service.caja_service import CajaService, CajaNoEncontrada, CajaEnConflicto, SedeNoOperable
from service.auth_service import ServicioNoDisponible, TokenInvalido
from api.auth_router import Respuesta, error, obtener_token, service as auth_service

router = APIRouter(prefix="/api/v1/sedes", tags=["Sedes"])
service = SedeService(repo=sede_repository)
caja_service = CajaService(repo=caja_repository, sede_service=service)

ERRORES = {
    ValueError: 400, TokenInvalido: 401, SinPermiso: 403,
    SedeNoEncontrada: 404, CajaNoEncontrada: 404,
    SedeEnConflicto: 409, CajaEnConflicto: 409,
    SedeNoOperable: 422, ServicioNoDisponible: 503,
}


def rol_del_token(token: Optional[str]) -> str:
    if not token:
        raise TokenInvalido("Debe enviar el token")
    return auth_service.validar_token(token)["rol"]


# ── HU-001: Sedes ─────────────────────────────────────────────
@router.post("/registrar-sede", response_model=Respuesta[SedeResponse],
             status_code=status.HTTP_201_CREATED, summary="Registrar sede (Administrador)")
def registrar_sede(datos: SedeCreate, token: Optional[str] = Depends(obtener_token)):
    try:
        sede = service.registrar(datos, rol_del_token(token))
        return Respuesta(codigo=201, mensaje="Sede registrada correctamente", datos=sede)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/consultar-sedes-activas", response_model=Respuesta[list[SedeResponse]],
            summary="Consultar sedes activas")
def consultar_sedes_activas():
    try:
        return Respuesta(mensaje="Sedes activas consultadas correctamente",
                         datos=service.consultar_activas())
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.put("/actualizar-datos-de-sede", response_model=Respuesta[SedeResponse],
            summary="Actualizar datos de sede")
def actualizar_sede(datos: SedeCreate, sedeId: str = Query(..., examples=["SED-01"])):
    try:
        return Respuesta(mensaje="Sede actualizada correctamente",
                         datos=service.actualizar(sedeId, datos))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.delete("/inactivar-sede", response_model=Respuesta[SedeResponse],
               summary="Inactivar sede (Administrador)")
def inactivar_sede(sedeId: str = Query(..., examples=["SED-02"]),
                   token: Optional[str] = Depends(obtener_token)):
    try:
        return Respuesta(mensaje="Sede inactivada correctamente",
                         datos=service.inactivar(sedeId, rol_del_token(token)))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


# ── HU-002: Cajas POS ─────────────────────────────────────────
@router.post("/registrar-caja-pos", response_model=Respuesta[CajaResponse],
             status_code=status.HTTP_201_CREATED, summary="Registrar caja POS (Administrador)")
def registrar_caja(datos: CajaCreate, token: Optional[str] = Depends(obtener_token)):
    try:
        caja = caja_service.registrar(datos, rol_del_token(token))
        return Respuesta(codigo=201, mensaje="Caja registrada correctamente", datos=caja)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/consultar-cajas-por-sede", response_model=Respuesta[list[CajaResponse]],
            summary="Consultar cajas por sede")
def consultar_cajas(sedeId: str = Query(..., examples=["SED-04"])):
    try:
        return Respuesta(mensaje="Cajas consultadas correctamente",
                         datos=caja_service.consultar_por_sede(sedeId))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.delete("/inactivar-caja-pos", response_model=Respuesta[CajaResponse],
               summary="Inactivar caja POS (Administrador)")
def inactivar_caja(cajaId: str = Query(..., examples=["CAJ-0412"]),
                   token: Optional[str] = Depends(obtener_token)):
    try:
        return Respuesta(mensaje="Caja inactivada correctamente",
                         datos=caja_service.inactivar(cajaId, rol_del_token(token)))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))