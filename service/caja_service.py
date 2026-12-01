# CAPA SERVICIO — cajas POS (HU-002) y validación interna (HU-034)
# No importa nada de FastAPI.

from domain.caja import CajaCreate, CajaResponse, CajaValidada
from repository.caja_repo import CajaRepository
from service.sede_service import SedeService, SinPermiso
from service.auth_service import ServicioNoDisponible

ROL_ADMIN = "ADMINISTRADOR"
TOPE_EFECTIVO_DEFECTO = 1500000   # RN-05


class CajaNoEncontrada(Exception):
    """La caja no existe (404)."""


class CajaEnConflicto(Exception):
    """Choca con una regla del negocio (409)."""


class SedeNoOperable(Exception):
    """La sede no existe o está inactiva (422)."""


class CajaService:

    def __init__(self, repo: CajaRepository, sede_service: SedeService = None):
        # Inyección de dependencias
        self.repo = repo
        self.sede_service = sede_service

    # ── Ayudantes ─────────────────────────────────────────────
    def _repo(self, operacion, *args):
        try:
            return operacion(*args)
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

    def _solo_admin(self, rol: str):
        if rol != ROL_ADMIN:
            raise SinPermiso("Solo el rol Administrador puede realizar esta operación")

    # ── HU-002: registrar caja ────────────────────────────────
    def registrar(self, datos: CajaCreate, rol: str) -> CajaResponse:
        self._solo_admin(rol)
        _, sede = self.sede_service.validar_sede(datos.sedeId)
        if not sede.existe or not sede.activa:
            raise SedeNoOperable("No se pueden registrar cajas en una sede inactiva")
        if self._repo(self.repo.obtener_por_codigo_en_sede, datos.sedeId, datos.codigo):
            raise CajaEnConflicto("Ya existe una caja con ese código en la sede")
        c = self._repo(self.repo.crear, datos.sedeId, datos.codigo, datos.serial,
                       TOPE_EFECTIVO_DEFECTO)
        return CajaResponse(**c.to_response())

    # ── HU-002: consultar cajas por sede ──────────────────────
    def consultar_por_sede(self, sede_id: str) -> list[CajaResponse]:
        return [CajaResponse(**c.to_response())
                for c in self._repo(self.repo.obtener_por_sede, sede_id)]

    # ── HU-002: inactivar caja ────────────────────────────────
    def inactivar(self, caja_id: str, rol: str) -> CajaResponse:
        self._solo_admin(rol)
        c = self._repo(self.repo.obtener_por_id, caja_id)
        if not c:
            raise CajaNoEncontrada("La caja no existe")
        try:
            c.inactivar()   # la regla está en el dominio
        except PermissionError as e:
            raise CajaEnConflicto(str(e))
        return CajaResponse(**c.to_response())

    # ── HU-034: validar caja (API interna) ────────────────────
    def validar_caja(self, caja_id: str, sede_id: str) -> tuple[str, CajaValidada]:
        c = self._repo(self.repo.obtener_por_id, caja_id)
        if not c:
            raise CajaNoEncontrada("La caja no existe")
        if not c.pertenece_a(sede_id):
            mensaje, activa = "La caja no pertenece a la sede indicada", False
        elif not c.esta_activa():
            mensaje, activa = f"La caja está {c.estado}", False
        else:
            mensaje, activa = "Caja válida", True
        return mensaje, CajaValidada(
            cajaId=c.id, sedeId=c.sede_id, activa=activa, topeEfectivo=c.tope_efectivo
        )