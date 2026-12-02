# CAPA API — API interna MOD-05 Abastecimiento → MOD-04 Inventario (HU-041)

from fastapi import APIRouter
from api.auth_router import Respuesta, error
from domain.lote import OrdenEntradaCreate, LotesEntradaResponse
from service.entrada_service import entrada_service

router = APIRouter(prefix="/internal/inventario", tags=["Interno · Inventario"])


@router.post("/crear-lote-entrada", status_code=201,
             response_model=Respuesta[LotesEntradaResponse],
             summary="Crear lotes al recibir una compra",
             description="API interna MOD-05 → MOD-04. Crea los lotes de una orden de entrada "
                         "e incrementa el stock de la sede. Es todo o nada.")
def crear_lote_entrada(orden: OrdenEntradaCreate):
    try:
        datos = entrada_service.crear_lotes_entrada(orden)
        return Respuesta(codigo=201, mensaje="Lotes creados correctamente", datos=datos)
    except ValueError as e:
        return error(422, str(e))
    except ConnectionError:
        return error(503, "El servicio no está disponible en este momento. Intente más tarde")