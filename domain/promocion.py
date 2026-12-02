# CAPA DOMINIO — Promociones y precio vigente (HU-031)
# No importa nada de FastAPI ni de base de datos.

from datetime import date
from typing import Optional
from pydantic import BaseModel


# ── Entidad ───────────────────────────────────────────────────
class Promocion:
    def __init__(self, id: str, producto_id: int, sede_id: str, precio: float,
                 desde: date, hasta: date, activa: bool = True):
        self.id = id
        self.producto_id = producto_id
        self.sede_id = sede_id
        self.precio = precio
        self.desde = desde
        self.hasta = hasta
        self.activa = activa

    # REGLA: la promoción aplica solo en su sede y dentro de sus fechas
    def vigente_en(self, sede_id: str, fecha: date) -> bool:
        return self.activa and self.sede_id == sede_id and self.desde <= fecha <= self.hasta


# ── Schema de SALIDA ──────────────────────────────────────────
class PrecioVigente(BaseModel):
    productoId:      str
    precio:          float
    tasaIVA:         int
    promocionId:     Optional[str] = None
    precioAplicable: float