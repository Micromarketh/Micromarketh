# CAPA DOMINIO — Medios de pago de la venta (HU-011)
# No importa nada de FastAPI ni de base de datos.

from typing import Optional
from pydantic import BaseModel, Field

TIPOS_PAGO = ("EFECTIVO", "TARJETA", "MIXTO")


# ── Entidad ───────────────────────────────────────────────────
class Pago:
    def __init__(self, id: str, venta_id: str, tipo: str, recibido: float,
                 aplicado: float, cambio: float, autorizacion: Optional[str] = None):
        self.id = id
        self.venta_id = venta_id
        self.tipo = tipo
        self.recibido = recibido
        self.aplicado = aplicado          # lo que se abona al total de la venta
        self.cambio = cambio
        self.autorizacion = autorizacion  # código de la pasarela (tarjeta)


# ── Schema de ENTRADA ─────────────────────────────────────────
class PagoCreate(BaseModel):
    ventaId:       str = Field(examples=["V-0001-000452"])
    tipo:          str = Field(examples=["EFECTIVO"])
    montoEfectivo: float = Field(0, examples=[50000])
    montoTarjeta:  float = Field(0, examples=[0])
    tarjeta:       Optional[str] = Field(None, examples=["4111111111111111"])


# ── Schema de SALIDA ──────────────────────────────────────────
class PagoResponse(BaseModel):
    pagoId:         str
    ventaId:        str
    tipo:           str
    recibido:       float
    cambio:         float
    saldoPendiente: float