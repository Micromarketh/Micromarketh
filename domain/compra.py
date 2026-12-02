# CAPA DOMINIO — Proveedores y órdenes de entrada por factura (HU-021)
# No importa nada de FastAPI ni de base de datos.

from datetime import date
from pydantic import BaseModel, Field
from domain.lote import ItemEntrada


# ── Entidades ─────────────────────────────────────────────────
class Proveedor:
    def __init__(self, nit: str, nombre: str, estado: str = "ACTIVO"):
        self.nit = nit
        self.nombre = nombre
        self.estado = estado

    def esta_activo(self) -> bool:
        return self.estado == "ACTIVO"


class OrdenEntrada:
    def __init__(self, id: str, proveedor_nit: str, factura: str, sede_id: str,
                 lotes: dict[str, int], fecha: date, estado: str = "REGISTRADA"):
        self.id = id
        self.proveedor_nit = proveedor_nit
        self.factura = factura
        self.sede_id = sede_id
        self.lotes = lotes          # lote_id -> cantidad recibida
        self.fecha = fecha
        self.estado = estado


# ── Schemas de ENTRADA ────────────────────────────────────────
class OrdenEntradaRegistro(BaseModel):
    proveedorNit: str = Field(examples=["900123456-7"])
    factura:      str = Field(examples=["FV-5521"])
    sedeId:       str = Field(examples=["SED-01"])
    items:        list[ItemEntrada]


# ── Schemas de SALIDA ─────────────────────────────────────────
class OrdenEntradaResponse(BaseModel):
    ordenEntradaId: str
    proveedorNit:   str
    factura:        str
    lotesCreados:   int
    estado:         str


class OrdenEntradaHistorial(OrdenEntradaResponse):
    sedeId: str
    fecha:  date