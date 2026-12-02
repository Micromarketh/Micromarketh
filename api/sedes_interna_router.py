# CAPA API — endpoints INTERNOS de Sedes (HU-034, HU-054)
# Los consumen otros módulos, no las aplicaciones cliente.

from typing import Optional
from fastapi import APIRouter, Query
from domain.caja import CajaValidada
from domain.sede import SedeValidada
from repository.caja_repo import caja_repository
from repository.sede_repo import sede_repository
from service.caja_service import CajaService, CajaNoEncontrada
from service.sede_service import SedeService
from service.auth_service import ServicioNoDisponible
from api.auth_router import Respuesta, error

router = APIRouter(prefix="/internal/sedes", tags=["Interno · Sedes"])
caja_service = CajaService(repo=caja_repository)
sede_service = SedeService(repo=sede_repository)

ERRORES = {CajaNoEncontrada: 404, ServicioNoDisponible: 503, ValueError: 400}


# ── HU-034 ────────────────────────────────────────────────────
@router.get("/validar-caja", response_model=Respuesta[CajaValidada],
            summary="Validar que la caja esté activa en la sede",
            description="API interna MOD-03 → MOD-01. Confirma si la caja pertenece a la "
                        "sede y está activa, y devuelve su tope de efectivo (RN-05).")
def validar_caja(cajaId: str = Query(..., examples=["CAJ-0412"]),
                 sedeId: str = Query(..., examples=["SED-04"])):
    try:
        mensaje, datos = caja_service.validar_caja(cajaId, sedeId)
        return Respuesta(mensaje=mensaje, datos=datos)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


# ── HU-054 ────────────────────────────────────────────────────
@router.get("/validar-sede-usuario", response_model=Respuesta[SedeValidada],
            summary="Validar la sede antes de asignarla a un usuario",
            description="API interna MOD-06 → MOD-01. Confirma si la sede existe y está "
                        "activa. No modifica datos.")
def validar_sede_usuario(sedeId: Optional[str] = Query(None, examples=["SED-03"])):
    try:
        mensaje, datos = sede_service.validar_sede(sedeId)
        return Respuesta(mensaje=mensaje, datos=datos)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))
    

# ── HU-038 ────────────────────────────────────────────────────
from domain.sede import SedesTraslado


@router.get("/validar-sede-activa", response_model=Respuesta[SedesTraslado],
            summary="Validar las sedes de origen y destino de un traslado",
            description="API interna MOD-04 → MOD-01. Informa si la sede de origen y la de "
                        "destino están activas. No modifica datos.")
def validar_sede_activa(sedeOrigenId: Optional[str] = Query(None, examples=["SED-01"]),
                        sedeDestinoId: Optional[str] = Query(None, examples=["SED-03"])):
    try:
        mensaje, datos = sede_service.validar_sedes_traslado(sedeOrigenId, sedeDestinoId)
        return Respuesta(mensaje=mensaje, datos=datos)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))
    