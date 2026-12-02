# CAPA DOMINIO — Sede y reglas de negocio (HU-001, HU-054)
# No importa nada de FastAPI ni de base de datos.

from pydantic import BaseModel, Field, field_validator


# ── Schemas de ENTRADA (HU-001) ───────────────────────────────
class SedeCreate(BaseModel):
    codigo:    str = Field(..., min_length=3, max_length=10, examples=["BGA-04"])
    nombre:    str = Field(..., min_length=3, examples=["Micromarket Cabecera"])
    direccion: str = Field(..., min_length=5, examples=["Cra 33 # 45-20"])
    ciudad:    str = Field(..., min_length=3, examples=["Bucaramanga"])

    @field_validator("codigo")
    @classmethod
    def codigo_mayusculas(cls, v):
        return v.strip().upper()

    @field_validator("nombre", "direccion", "ciudad")
    @classmethod
    def limpiar_texto(cls, v):
        return v.strip()


# ── Schemas de SALIDA ─────────────────────────────────────────
class SedeResponse(BaseModel):
    sedeId: str
    codigo: str
    nombre: str
    ciudad: str
    estado: str


class SedeValidada(BaseModel):   # HU-054
    sedeId: str
    existe: bool
    activa: bool


# ── Entidad del dominio ───────────────────────────────────────
class Sede:
    def __init__(self, id: str, codigo: str, nombre: str, direccion: str, ciudad: str,
                 estado: str = "ACTIVA", turnos_abiertos: bool = False,
                 traslados_pendientes: bool = False):
        self.id = id
        self.codigo = codigo
        self.nombre = nombre
        self.direccion = direccion
        self.ciudad = ciudad
        self.estado = estado
        # Simulados: los reales llegan con HU-013 (turnos) y HU-018 (traslados)
        self.turnos_abiertos = turnos_abiertos
        self.traslados_pendientes = traslados_pendientes

    # REGLA: solo una sede ACTIVA opera
    def esta_activa(self) -> bool:
        return self.estado == "ACTIVA"

    # REGLA: no se inactiva con turnos abiertos o traslados pendientes
    def inactivar(self):
        if not self.esta_activa():
            raise ValueError("La sede ya está inactiva")
        if self.traslados_pendientes:
            raise PermissionError("La sede tiene traslados pendientes y no puede inactivarse")
        if self.turnos_abiertos:
            raise PermissionError("La sede tiene cajas con turno abierto y no puede inactivarse")
        self.estado = "INACTIVA"

    def to_response(self) -> dict:
        return {"sedeId": self.id, "codigo": self.codigo, "nombre": self.nombre,
                "ciudad": self.ciudad, "estado": self.estado}
    

# ── Schema de SALIDA de la validación de traslado (HU-038) ────
class SedesTraslado(BaseModel):
    sedeOrigenId:  str
    origenActiva:  bool
    sedeDestinoId: str
    destinoActiva: bool