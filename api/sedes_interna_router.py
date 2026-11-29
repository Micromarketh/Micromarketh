# CAPA API — endpoint INTERNO de Sedes (HU-034)
# Lo consume Ventas POS (MOD-03 → MOD-01), no las aplicaciones cliente.

from fastapi import APIRouter, Query
from domain.caja import CajaValidada
from repository.caja_repo import caja_repository
from service.caja_service import CajaService, CajaNoEncontrada
from service.auth_service import ServicioNoDisponible
from api.auth_router import Respuesta, error

router = APIRouter(prefix="/internal/sedes", tags=["Interno · Sedes"])
service = CajaService(repo=caja_repository)

ERRORES = {CajaNoEncontrada: 404, ServicioNoDisponible: 503}


@router.get("/validar-caja", response_model=Respuesta[CajaValidada],
            summary="Validar que la caja esté activa en la sede",
            description="API interna MOD-03 → MOD-01. Confirma si la caja pertenece a la "
                        "sede y está activa, y devuelve su tope de efectivo (RN-05).")
def validar_caja(cajaId: str = Query(..., examples=["CAJ-0412"]),
                 sedeId: str = Query(..., examples=["SED-04"])):
    try:
        mensaje, datos = service.validar_caja(cajaId, sedeId)
        return Respuesta(mensaje=mensaje, datos=datos)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))