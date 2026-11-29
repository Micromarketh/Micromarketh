# CAPA DOMINIO — Sede y reglas de validación (HU-054)
# No importa nada de FastAPI ni de base de datos.

from pydantic import BaseModel


# ── Schema de SALIDA ──────────────────────────────────────────
class SedeValidada(BaseModel):
    sedeId: str
    existe: bool
    activa: bool


# ── Entidad del dominio ───────────────────────────────────────
class Sede:
    def __init__(self, id: str, nombre: str, estado: str = "ACTIVA"):
        self.id = id
        self.nombre = nombre
        self.estado = estado

    # REGLA: solo una sede ACTIVA puede asignarse a un usuario
    def esta_activa(self) -> bool:
        return self.estado == "ACTIVA"