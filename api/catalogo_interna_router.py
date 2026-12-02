# CAPA API — endpoint INTERNO de Catálogo (HU-037)
# Lo consume Inventario (MOD-04 → MOD-02), no las aplicaciones cliente.

from typing import Optional
from fastapi import APIRouter, Query
from domain.precio import ProductoValidado
from api.catalogo_router import service
from service.auth_service import ServicioNoDisponible
from api.auth_router import Respuesta, error

router = APIRouter(prefix="/internal/catalogo", tags=["Interno · Catálogo"])

ERRORES = {ValueError: 400, ServicioNoDisponible: 503}


@router.get("/validar-producto", response_model=Respuesta[ProductoValidado],
            summary="Validar que el producto exista y esté activo",
            description="API interna MOD-04 → MOD-02. Informa si el producto existe, si está "
                        "activo, su nombre y su categoría. No modifica datos.")
def validar_producto(productoId: Optional[str] = Query(None, examples=["PRD-00001"])):
    try:
        mensaje, datos = service.validar_producto(productoId)
        return Respuesta(mensaje=mensaje, datos=datos)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))