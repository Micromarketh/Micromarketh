# CAPA DOMINIO — Factura electrónica y comprobante de devolución (HU-012)
# No importa nada de FastAPI ni de base de datos.

from typing import Optional
from pydantic import BaseModel, Field

EMITIDA = "EMITIDA"
PENDIENTE = "PENDIENTE"     # el proveedor no respondió: queda para reintento


# ── Entidades ─────────────────────────────────────────────────
class Factura:
    def __init__(self, id: str, venta_id: str, total: float,
                 estado: str = PENDIENTE, cufe: Optional[str] = None):
        self.id = id
        self.venta_id = venta_id
        self.total = total
        self.estado = estado
        self.cufe = cufe

    def emitir(self, cufe: str):
        self.cufe = cufe
        self.estado = EMITIDA


class Devolucion:
    def __init__(self, id: str, venta_id: str, factura_id: str,
                 producto_id: int, cantidad: int, valor: float):
        self.id = id
        self.venta_id = venta_id
        self.factura_id = factura_id
        self.producto_id = producto_id
        self.cantidad = cantidad
        self.valor = valor


# ── Schemas de ENTRADA ────────────────────────────────────────
class FacturaCreate(BaseModel):
    ventaId: str = Field(examples=["V-0001-000460"])


class DevolucionCreate(BaseModel):
    ventaId:    str = Field(examples=["V-0001-000460"])
    productoId: int = Field(examples=[1])
    cantidad:   int = Field(examples=[2])


# ── Schemas de SALIDA ─────────────────────────────────────────
class FacturaResponse(BaseModel):
    facturaId: str
    ventaId:   str
    cufe:      Optional[str]
    total:     float
    estado:    str


class DevolucionResponse(BaseModel):
    comprobanteId: str
    ventaId:       str
    facturaId:     str
    productoId:    int
    cantidad:      int
    valor:         float
    