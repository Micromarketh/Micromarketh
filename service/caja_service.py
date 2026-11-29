# CAPA SERVICIO — validar caja para otros módulos (HU-034)
# No importa nada de FastAPI.

from domain.caja import CajaValidada
from repository.caja_repo import CajaRepository
from service.auth_service import ServicioNoDisponible


class CajaNoEncontrada(Exception):
    """La caja no existe (404)."""


class CajaService:

    def __init__(self, repo: CajaRepository):
        # Inyección de dependencia
        self.repo = repo

    def validar_caja(self, caja_id: str, sede_id: str) -> tuple[str, CajaValidada]:
        try:
            c = self.repo.obtener_por_id(caja_id)
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")
        if not c:
            raise CajaNoEncontrada("La caja no existe")

        # Reglas del dominio
        if not c.pertenece_a(sede_id):
            mensaje, activa = "La caja no pertenece a la sede indicada", False
        elif not c.esta_activa():
            mensaje, activa = f"La caja está {c.estado}", False
        else:
            mensaje, activa = "Caja válida", True

        return mensaje, CajaValidada(
            cajaId=c.id, sedeId=c.sede_id, activa=activa, topeEfectivo=c.tope_efectivo
        )