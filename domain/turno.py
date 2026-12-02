# CAPA DOMINIO — Turnos de caja (HU-013)
# No importa nada de FastAPI ni de base de datos.

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

ABIERTO = "ABIERTO"
CERRADO = "CERRADO"


# ── Entidad ───────────────────────────────────────────────────
class Turno:
    def __init__(self, id: str, caja_id: str, cajero: str, base: int,
                 estado: str = ABIERTO, apertura: Optional[datetime] = None):
        self.id = id
        self.caja_id = caja_id
        self.cajero = cajero
        self.base = base
        self.estado = estado
        self.apertura = apertura or datetime.now()

    def esta_abierto(self) -> bool:
        return self.estado == ABIERTO


# ── Schema de ENTRADA ─────────────────────────────────────────
class TurnoCreate(BaseModel):
    cajaId: str = Field(examples=["CAJ-0101"])
    base:   int = Field(examples=[200000])


# ── Schemas de SALIDA ─────────────────────────────────────────
class TurnoResponse(BaseModel):
    turnoId: str
    cajaId:  str
    cajero:  str
    base:    int
    estado:  str


class TurnoHistorial(TurnoResponse):
    apertura: datetime