# CAPA API — Turnos de caja (HU-013) · MOD-03 Ventas y Facturación POS

from typing import Optional
from fastapi import APIRouter, Depends, Query
from api.auth_router import Respuesta, error, obtener_token, service as auth_service
from domain.turno import TurnoCreate, TurnoResponse, TurnoHistorial
from service.turno_service import turno_service, NoEncontrado, Conflicto, Prohibido

router = APIRouter(prefix="/api/v1/ventas", tags=["Ventas · Turnos de caja"])

ERRORES = {ValueError: 422, NoEncontrado: 404, Conflicto: 409, Prohibido: 403}
MSG_503 = "El servicio no está disponible en este momento. Intente más tarde"


def _sesion(token: str):
    """Valida el token con MOD-06 y devuelve (usuario, rol)."""
    payload = auth_service.validar_token(token)
    leer = payload.get if isinstance(payload, dict) else (lambda k: getattr(payload, k, None))
    return leer("usuario") or leer("sub"), leer("rol")


def _ejecutar(token: str, accion, mensaje: str, codigo: int = 200):
    try:
        usuario, rol = _sesion(token)
    except ConnectionError:
        return error(503, MSG_503)
    except Exception as e:
        return error(401, str(e) or "Token inválido o expirado")
    try:
        return Respuesta(codigo=codigo, mensaje=mensaje, datos=accion(usuario, rol))
    except ConnectionError:
        return error(503, MSG_503)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/abrir-turno-de-caja", status_code=201, response_model=Respuesta[TurnoResponse],
             summary="Abrir el turno de caja",
             description="El cajero autenticado abre un turno en una caja ACTIVA con su monto base. "
                         "Una caja solo puede tener un turno ABIERTO (RN-04).")
def abrir_turno(datos: TurnoCreate, token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: turno_service.abrir(datos, usuario, rol),
                     "Turno abierto correctamente", 201)


@router.get("/consultar-historial-de-turnos", response_model=Respuesta[list[TurnoHistorial]],
            summary="Consultar el historial de turnos de una caja")
def historial_turnos(cajaId: Optional[str] = Query(None, examples=["CAJ-0412"]),
                     token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: turno_service.historial(cajaId),
                     "Historial de turnos")