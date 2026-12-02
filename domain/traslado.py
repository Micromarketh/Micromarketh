# CAPA DOMINIO — Traslados entre sedes (HU-018)
# No importa nada de FastAPI ni de base de datos.

from datetime import datetime
from pydantic import BaseModel, Field

# Estados permitidos (RN-06): SOLICITADO → EN TRÁNSITO → RECIBIDO
SOLICITADO = "SOLICITADO"
EN_TRANSITO = "EN TRÁNSITO"
RECIBIDO = "RECIBIDO"
CANCELADO = "CANCELADO"


# ── Entidad ───────────────────────────────────────────────────
class Traslado:
    def __init__(self, id: str, origen: str, destino: str,
                 items: dict[int, int], estado: str = SOLICITADO):
        self.id = id
        self.origen = origen
        self.destino = destino
        self.items = items              # producto_id -> cantidad reservada
        self.estado = estado
        self.trazabilidad: list[tuple[str, datetime]] = [(estado, datetime.now())]

    def cambiar_estado(self, nuevo: str):
        self.estado = nuevo
        self.trazabilidad.append((nuevo, datetime.now()))

    def reserva_activa(self) -> bool:
        """Las unidades siguen reservadas mientras el traslado no termine."""
        return self.estado in (SOLICITADO, EN_TRANSITO)


# ── Schemas de ENTRADA ────────────────────────────────────────
class ItemTraslado(BaseModel):
    productoId: int = Field(examples=[1])
    cantidad:   int = Field(examples=[20])


class TrasladoCreate(BaseModel):
    sedeOrigenId:  str = Field(examples=["SED-01"])
    sedeDestinoId: str = Field(examples=["SED-03"])
    items:         list[ItemTraslado]


# ── Schemas de SALIDA ─────────────────────────────────────────
class TrasladoResponse(BaseModel):
    trasladoId: str
    origen:     str
    destino:    str
    items:      int
    estado:     str


class EventoTraslado(BaseModel):
    estado: str
    fecha:  datetime


class TrasladoDetalle(TrasladoResponse):
    trazabilidad: list[EventoTraslado]