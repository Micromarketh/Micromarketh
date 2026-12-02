# CAPA API — API interna MOD-03 Ventas → MOD-02 Catálogo (HU-031)

from typing import Optional
from fastapi import APIRouter, Query
from api.auth_router import Respuesta, error
from domain.promocion import PrecioVigente
from service.precio_vigente_service import precio_vigente_service, NoEncontrado

router = APIRouter(prefix="/internal/catalogo", tags=["Interno · Catálogo"])

MSG_503 = "El servicio no está disponible en este momento. Intente más tarde"


@router.get("/precio-vigente", response_model=Respuesta[PrecioVigente],
            summary="Obtener el precio vigente de un ítem escaneado",
            description="API interna MOD-03 → MOD-02. Devuelve el precio, la tasa de IVA y la "
                        "promoción vigente del producto en la sede y fecha indicadas.")
def precio_vigente(codigoBarras: Optional[str] = Query(None, examples=["7702511000014"]),
                   sedeId: Optional[str] = Query(None, examples=["SED-01"]),
                   fecha: Optional[str] = Query(None, examples=["2026-10-25"])):
    try:
        datos = precio_vigente_service.obtener(codigoBarras, sedeId, fecha)
        return Respuesta(mensaje="Precio vigente obtenido", datos=datos)
    except ConnectionError:
        return error(503, MSG_503)
    except NoEncontrado as e:
        return error(404, str(e))
    except ValueError as e:
        return error(400, str(e))