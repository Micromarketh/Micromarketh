# CAPA SERVICIO — sedes (HU-001) y validación interna (HU-054)
# No importa nada de FastAPI.

from typing import Optional
from domain.sede import SedeCreate, SedeResponse, SedeValidada
from repository.sede_repo import SedeRepository
from service.auth_service import ServicioNoDisponible

ROL_ADMIN = "ADMINISTRADOR"


class SedeNoEncontrada(Exception):
    """La sede no existe (404)."""


class SedeEnConflicto(Exception):
    """Choca con una regla del negocio (409)."""


class SinPermiso(Exception):
    """El rol no puede hacer la operación (403)."""


class SedeService:

    def __init__(self, repo: SedeRepository):
        # Inyección de dependencia
        self.repo = repo

    # ── Ayudantes ─────────────────────────────────────────────
    def _repo(self, operacion, *args):
        try:
            return operacion(*args)
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

    def _solo_admin(self, rol: str):
        if rol != ROL_ADMIN:
            raise SinPermiso("Solo el rol Administrador puede realizar esta operación")

    def _buscar(self, sede_id: str):
        s = self._repo(self.repo.obtener_por_id, sede_id)
        if not s:
            raise SedeNoEncontrada(f"La sede {sede_id} no existe")
        return s

    # ── HU-001 ────────────────────────────────────────────────
    def registrar(self, datos: SedeCreate, rol: str) -> SedeResponse:
        self._solo_admin(rol)
        if self._repo(self.repo.obtener_por_codigo, datos.codigo):
            raise SedeEnConflicto("Ya existe una sede con el código indicado")
        s = self._repo(self.repo.crear, datos.codigo, datos.nombre, datos.direccion, datos.ciudad)
        return SedeResponse(**s.to_response())

    def consultar_activas(self) -> list[SedeResponse]:
        return [SedeResponse(**s.to_response())
                for s in self._repo(self.repo.obtener_todos) if s.esta_activa()]

    def actualizar(self, sede_id: str, datos: SedeCreate) -> SedeResponse:
        self._buscar(sede_id)
        otra = self._repo(self.repo.obtener_por_codigo, datos.codigo)
        if otra and otra.id != sede_id:
            raise SedeEnConflicto("Ya existe una sede con el código indicado")
        s = self._repo(self.repo.actualizar, sede_id, datos.codigo, datos.nombre,
                       datos.direccion, datos.ciudad)
        return SedeResponse(**s.to_response())

    def inactivar(self, sede_id: str, rol: str) -> SedeResponse:
        self._solo_admin(rol)
        s = self._buscar(sede_id)
        try:
            s.inactivar()   # la regla está en el dominio
        except PermissionError as e:
            raise SedeEnConflicto(str(e))
        return SedeResponse(**s.to_response())

    # ── HU-054 ────────────────────────────────────────────────
    def validar_sede(self, sede_id: Optional[str]) -> tuple[str, SedeValidada]:
        if not sede_id:
            raise ValueError("El parámetro sedeId es obligatorio")
        s = self._repo(self.repo.obtener_por_id, sede_id)
        if not s:
            return "La sede no existe", SedeValidada(sedeId=sede_id, existe=False, activa=False)
        if not s.esta_activa():
            return "La sede está inactiva", SedeValidada(sedeId=s.id, existe=True, activa=False)
        return "Sede válida", SedeValidada(sedeId=s.id, existe=True, activa=True)