# CAPA API — Traslados entre sedes (HU-018)

from typing import Optional
from fastapi import APIRouter, Query
from api.auth_router import Respuesta, error
from domain.traslado import TrasladoCreate, TrasladoResponse, TrasladoDetalle
from service.traslado_service import traslado_service, NoEncontrado, Conflicto

router = APIRouter(prefix="/api/v1/traslados", tags=["Traslados entre sedes"])

ERRORES = {ValueError: 422, NoEncontrado: 404, Conflicto: 409}
MSG_503 = "El servicio no está disponible en este momento. Intente más tarde"


def _ejecutar(funcion, mensaje: str, codigo: int = 200):
    try:
        return Respuesta(codigo=codigo, mensaje=mensaje, datos=funcion())
    except ConnectionError:
        return error(503, MSG_503)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/solicitar-traslado-inter-sedes", status_code=201,
             response_model=Respuesta[TrasladoResponse],
             summary="Solicitar un traslado entre sedes",
             description="Valida que origen y destino sean distintas y activas, y reserva el stock en origen.")
def solicitar(datos: TrasladoCreate):
    return _ejecutar(lambda: traslado_service.solicitar(datos),
                     "Traslado solicitado correctamente", 201)


@router.post("/despachar-traslado", response_model=Respuesta[TrasladoResponse],
             summary="Despachar un traslado (SOLICITADO → EN TRÁNSITO)")
def despachar(trasladoId: Optional[str] = Query(None, examples=["TRS-00319"])):
    return _ejecutar(lambda: traslado_service.despachar(trasladoId), "Traslado despachado")


@router.put("/confirmar-recepcion-de-traslado", response_model=Respuesta[TrasladoResponse],
            summary="Confirmar la recepción (EN TRÁNSITO → RECIBIDO)")
def confirmar_recepcion(trasladoId: Optional[str] = Query(None, examples=["TRS-00319"])):
    return _ejecutar(lambda: traslado_service.confirmar_recepcion(trasladoId), "Traslado recibido")


@router.delete("/cancelar-traslado", response_model=Respuesta[TrasladoResponse],
               summary="Cancelar un traslado (solo SOLICITADO)")
def cancelar(trasladoId: Optional[str] = Query(None, examples=["TRS-00318"])):
    return _ejecutar(lambda: traslado_service.cancelar(trasladoId), "Traslado cancelado")


@router.post("/reasignar-traslado-a-otra-sede", response_model=Respuesta[TrasladoResponse],
             summary="Reasignar el destino de un traslado (solo SOLICITADO)")
def reasignar(trasladoId: Optional[str] = Query(None, examples=["TRS-00319"]),
              nuevaSedeDestinoId: Optional[str] = Query(None, examples=["SED-04"])):
    return _ejecutar(lambda: traslado_service.reasignar(trasladoId, nuevaSedeDestinoId),
                     "Traslado reasignado")


@router.get("/consultar-historial-de-traslados", response_model=Respuesta[list[TrasladoDetalle]],
            summary="Consultar el historial de traslados con su trazabilidad")
def historial(sedeId: Optional[str] = Query(None, examples=["SED-01"])):
    return _ejecutar(lambda: traslado_service.historial(sedeId), "Historial de traslados")