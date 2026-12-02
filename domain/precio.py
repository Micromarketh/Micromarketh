# CAPA DOMINIO — Precios, IVA y códigos de barras (HU-007)
# No importa nada de FastAPI ni de base de datos.

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator

TASAS_IVA = (0, 5, 19)   # tarifas de IVA en Colombia


# ── Schemas de ENTRADA ────────────────────────────────────────
class ActualizarTarifaRequest(BaseModel):
    productoId: int = Field(..., examples=[1])
    precio:     float = Field(..., gt=0, examples=[3400])
    tasaIva:    int = Field(..., examples=[5])

    @field_validator("tasaIva")
    @classmethod
    def iva_valido(cls, v):
        if v not in TASAS_IVA:
            raise ValueError("La tasa de IVA debe ser 0, 5 o 19")
        return v


class AsignarCodigoRequest(BaseModel):
    productoId:   int = Field(..., examples=[2])
    codigoBarras: str = Field(..., min_length=8, max_length=14, examples=["7702177000099"])

    @field_validator("codigoBarras")
    @classmethod
    def solo_numeros(cls, v):
        if not v.isdigit():
            raise ValueError("El código de barras solo puede tener números")
        return v


# ── Schemas de SALIDA ─────────────────────────────────────────
class PrecioResponse(BaseModel):
    productoId:   str
    nombre:       str
    codigoBarras: str
    precio:       float
    tasaIva:      int
    precioConIva: float


class CambioTarifa(BaseModel):
    productoId:       str
    precioAnterior:   float
    precioNuevo:      float
    ivaAnterior:      int
    ivaNuevo:         int
    usuario:          str
    fecha:            datetime


# ── Funciones del dominio ─────────────────────────────────────
def producto_id(id: int) -> str:
    return f"PRD-{id:05d}"


def a_precio_response(p) -> PrecioResponse:
    return PrecioResponse(
        productoId=producto_id(p.id), nombre=p.nombre, codigoBarras=p.codigo_barras,
        precio=p.precio, tasaIva=p.tasa_iva, precioConIva=p.precio_con_iva(),
    )


# ── Schema de SALIDA de la validación interna (HU-037) ────────
class ProductoValidado(BaseModel):
    productoId: str
    existe:     bool
    activo:     bool
    nombre:     Optional[str] = None
    categoria:  Optional[str] = None
