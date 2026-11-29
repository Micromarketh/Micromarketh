# CAPA DOMINIO — Caja y reglas de validación (HU-034)
# No importa nada de FastAPI ni de base de datos.

from pydantic import BaseModel

ESTADOS_NO_OPERABLES = ("BLOQUEADA", "INACTIVA")


# ── Schema de SALIDA ──────────────────────────────────────────
class CajaValidada(BaseModel):
    cajaId:       str
    sedeId:       str
    activa:       bool
    topeEfectivo: int


# ── Entidad del dominio ───────────────────────────────────────
class Caja:
    def __init__(self, id: str, sede_id: str, estado: str, tope_efectivo: int):
        self.id = id
        self.sede_id = sede_id
        self.estado = estado
        self.tope_efectivo = tope_efectivo   # RN-05: tope de efectivo de la sede

    # REGLA: BLOQUEADA o INACTIVA no se puede operar
    def esta_activa(self) -> bool:
        return self.estado not in ESTADOS_NO_OPERABLES

    # REGLA: la caja debe pertenecer a la sede consultada
    def pertenece_a(self, sede_id: str) -> bool:
        return self.sede_id == sede_id