# CAPA SERVICIO — roles y sedes de los usuarios (HU-025)
# No importa nada de FastAPI.

from domain.rol import (RolCreate, AsignarRolRequest, AsignarSedeRequest,
                        RolResponse, UsuarioAcceso, PermisoValidado)
from repository.rol_repo import RolRepository
from repository.usuario_repo import UsuarioRepository
from service.sede_service import SedeService
from service.auth_service import ServicioNoDisponible

ROL_ADMIN = "ADMINISTRADOR"


class SinPermisoRoles(Exception):
    """El rol no puede administrar roles (403)."""


class NoEncontrado(Exception):
    """Usuario o rol inexistente (404)."""


class RolEnConflicto(Exception):
    """El nombre del rol ya existe (409)."""


class SedeNoValida(Exception):
    """La sede no existe o no está activa (422)."""


class RolService:

    def __init__(self, rol_repo: RolRepository, usuario_repo: UsuarioRepository,
                 sede_service: SedeService):
        # Inyección de dependencias
        self.rol_repo = rol_repo
        self.usuario_repo = usuario_repo
        self.sede_service = sede_service

    # ── Ayudantes ─────────────────────────────────────────────
    def _repo(self, operacion, *args):
        try:
            return operacion(*args)
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

    def _solo_admin(self, rol: str):
        if rol != ROL_ADMIN:
            raise SinPermisoRoles("No tiene permisos para administrar roles")

    def _buscar_usuario(self, usuario_id: str):
        try:
            numero = int(usuario_id.split("-")[1])
        except (IndexError, ValueError):
            raise ValueError("El usuarioId debe tener el formato USR-0000")
        u = self._repo(self.usuario_repo.obtener_por_id, numero)
        if not u:
            raise NoEncontrado(f"El usuario {usuario_id} no existe")
        return u

    def _acceso(self, u) -> UsuarioAcceso:
        return UsuarioAcceso(usuarioId=f"USR-{u.id:04d}", sedes=u.sedes, rol=u.rol)

    # ── FUN-88: crear rol ─────────────────────────────────────
    def crear_rol(self, datos: RolCreate, rol: str) -> RolResponse:
        self._solo_admin(rol)
        if self._repo(self.rol_repo.obtener_por_nombre, datos.nombre):
            raise RolEnConflicto("Ya existe un rol con ese nombre")
        r = self._repo(self.rol_repo.crear, datos.nombre, datos.permisos)
        return RolResponse(**r.to_response())

    # ── FUN-87: asignar rol ───────────────────────────────────
    def asignar_rol(self, datos: AsignarRolRequest, rol: str) -> UsuarioAcceso:
        self._solo_admin(rol)
        u = self._buscar_usuario(datos.usuarioId)
        if not self._repo(self.rol_repo.obtener_por_nombre, datos.rol):
            raise NoEncontrado(f"El rol {datos.rol} no existe")
        u.rol = datos.rol   # aplica desde el siguiente token
        return self._acceso(u)

    # ── FUN-89: asignar sede (valida con HU-054) ──────────────
    def asignar_sede(self, datos: AsignarSedeRequest, rol: str) -> UsuarioAcceso:
        self._solo_admin(rol)
        u = self._buscar_usuario(datos.usuarioId)
        _, sede = self.sede_service.validar_sede(datos.sedeId)
        if not sede.existe or not sede.activa:
            raise SedeNoValida("La sede no existe o no está activa")
        if datos.sedeId not in u.sedes:
            u.sedes.append(datos.sedeId)
        return self._acceso(u)

    # ── FUN-86: validar permiso y rol ─────────────────────────
    def validar_permiso(self, payload: dict, endpoint: str) -> PermisoValidado:
        r = self._repo(self.rol_repo.obtener_por_nombre, payload["rol"])
        return PermisoValidado(
            usuarioId=f"USR-{int(payload['sub']):04d}",
            rol=payload["rol"],
            endpoint=endpoint,
            permitido=bool(r and r.tiene_permiso(endpoint)),
        )