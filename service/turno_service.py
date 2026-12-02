# CAPA SERVICIO — abrir turno de caja y consultar historial (HU-013)

from domain.turno import Turno, TurnoCreate, TurnoResponse, TurnoHistorial
from repository.turno_repo import turno_repository
from repository.caja_repo import caja_repository


class NoEncontrado(Exception):
    pass


class Conflicto(Exception):
    pass


class Prohibido(Exception):
    pass


class TurnoService:

    def __init__(self, repo=turno_repository, cajas=caja_repository):
        self.repo = repo
        self.cajas = cajas

    def _obtener_caja(self, caja_id: str):
        caja = self.cajas.obtener_por_id(caja_id)
        if not caja:
            raise NoEncontrado("La caja no existe")
        return caja

    # ── Abrir turno ─────────────────────────────────────────
    def abrir(self, datos: TurnoCreate, cajero: str, rol: str) -> TurnoResponse:
        self.repo.verificar_conexion()
        if rol != "CAJERO":
            raise Prohibido("Solo un cajero puede abrir un turno de caja")
        if datos.base < 0:
            raise ValueError("El monto base debe ser mayor o igual a cero")

        caja = self._obtener_caja(datos.cajaId)
        if caja.estado == "BLOQUEADA":
            raise ValueError("La caja está bloqueada y no puede abrir turno")
        if not caja.esta_activa():
            raise ValueError("La caja está inactiva y no puede abrir turno")

        # RN-04: una caja solo puede tener un turno ABIERTO
        if caja.turno_abierto or self.repo.turno_abierto(caja.id):
            raise Conflicto("La caja ya tiene un turno abierto")

        turno = self.repo.guardar(Turno(self.repo.siguiente_id(caja.id), caja.id,
                                        cajero, datos.base))
        caja.turno_abierto = True
        return self._a_response(turno)

    # ── Historial de turnos de una caja ─────────────────────
    def historial(self, caja_id: str) -> list[TurnoHistorial]:
        self.repo.verificar_conexion()
        if not caja_id:
            raise ValueError("El parámetro cajaId es obligatorio")
        self._obtener_caja(caja_id)
        return [TurnoHistorial(**self._a_response(t).model_dump(), apertura=t.apertura)
                for t in self.repo.por_caja(caja_id)]

    def _a_response(self, t: Turno) -> TurnoResponse:
        return TurnoResponse(turnoId=t.id, cajaId=t.caja_id, cajero=t.cajero,
                             base=t.base, estado=t.estado)


# Instancia única compartida
turno_service = TurnoService()