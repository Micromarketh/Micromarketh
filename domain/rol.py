# CAPA DOMINIO — Roles, permisos y sedes de los usuarios (HU-025)
# No importa nada de FastAPI ni de base de datos.

from pydantic import BaseModel, Field, field_validator


# ── Schemas de ENTRADA ────────────────────────────────────────
class RolCreate(BaseModel):
    nombre:   str = Field(..., min_length=3, examples=["SUPERVISOR"])
    permisos: list[str] = Field(..., min_length=1,
                                examples=[["/api/v1/sedes", "/api/v1/productos"]])

    @field_validator("nombre")
    @classmethod
    def nombre_mayusculas(cls, v):
        return v.strip().upper()


class AsignarRolRequest(BaseModel):
    usuarioId: str = Field(..., examples=["USR-0003"])
    rol:       str = Field(..., examples=["SUPERVISOR"])

    @field_validator("rol")
    @classmethod
    def rol_mayusculas(cls, v):
        return v.strip().upper()


class AsignarSedeRequest(BaseModel):
    usuarioId: str = Field(..., examples=["USR-0003"])
    sedeId:    str = Field(..., examples=["SED-03"])


# ── Schemas de SALIDA ─────────────────────────────────────────
class RolResponse(BaseModel):
    nombre:   str
    permisos: list[str]


class UsuarioAcceso(BaseModel):
    usuarioId: str
    sedes:     list[str]
    rol:       str


class PermisoValidado(BaseModel):
    usuarioId: str
    rol:       str
    endpoint:  str
    permitido: bool


# ── Entidad del dominio ───────────────────────────────────────
class Rol:
    def __init__(self, nombre: str, permisos: list[str]):
        self.nombre = nombre
        self.permisos = permisos   # prefijos de endpoints permitidos; "*" = todos

    # REGLA: el rol tiene permiso si el endpoint empieza por alguno de sus prefijos
    def tiene_permiso(self, endpoint: str) -> bool:
        return "*" in self.permisos or any(endpoint.startswith(p) for p in self.permisos)

    def to_response(self) -> dict:
        return {"nombre": self.nombre, "permisos": self.permisos}