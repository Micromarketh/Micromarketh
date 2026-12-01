# CAPA DOMINIO — Caja POS y reglas de negocio (HU-002, HU-034)
# No importa nada de FastAPI ni de base de datos.

from pydantic import BaseModel, Field, field_validator

ESTADOS_NO_OPERABLES = ("BLOQUEADA", "INACTIVA")


# ── Schema de ENTRADA (HU-002) ────────────────────────────────
class CajaCreate(BaseModel):
    sedeId: str = Field(..., examples=["SED-04"])
    codigo: str = Field(..., min_length=3, examples=["CAJA-01"])
    serial: str = Field(..., min_length=3, examples=["POS-SN-88231"])

    @field_validator("codigo", "serial")
    @classmethod
    def mayusculas(cls, v):
        return v.strip().upper()


# ── Schemas de SALIDA ─────────────────────────────────────────
class CajaResponse(BaseModel):          # HU-002
    cajaId: str
    sedeId: str
    codigo: str
    estado: str


class CajaValidada(BaseModel):          # HU-034
    cajaId:       str
    sedeId:       str
    activa:       bool
    topeEfectivo: int


# ── Entidad del dominio ───────────────────────────────────────
class Caja:
    def __init__(self, id: str, sede_id: str, estado: str, tope_efectivo: int,
                 codigo: str = "", serial: str = "", turno_abierto: bool = False):
        self.id = id
        self.sede_id = sede_id
        self.estado = estado
        self.tope_efectivo = tope_efectivo   # RN-05: tope de efectivo de la sede
        self.codigo = codigo
        self.serial = serial
        # Simulado: el turno real llega con HU-013
        self.turno_abierto = turno_abierto

    # REGLA: BLOQUEADA o INACTIVA no se puede operar
    def esta_activa(self) -> bool:
        return self.estado not in ESTADOS_NO_OPERABLES

    # REGLA: la caja debe pertenecer a la sede consultada
    def pertenece_a(self, sede_id: str) -> bool:
        return self.sede_id == sede_id

    # REGLA: no se inactiva una caja con turno abierto
    def inactivar(self):
        if self.estado == "INACTIVA":
            raise ValueError("La caja ya está inactiva")
        if self.turno_abierto:
            raise PermissionError("La caja tiene un turno abierto y no puede inactivarse")
        self.estado = "INACTIVA"

    def to_response(self) -> dict:
        return {"cajaId": self.id, "sedeId": self.sede_id,
                "codigo": self.codigo, "estado": self.estado}