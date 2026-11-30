# CAPA SERVICIO — validar sede para otros módulos (HU-054)
# No importa nada de FastAPI. No modifica datos.

from typing import Optional
from domain.sede import SedeValidada
from repository.sede_repo import SedeRepository
from service.auth_service import ServicioNoDisponible


class SedeService:

    def __init__(self, repo: SedeRepository):
        # Inyección de dependencia
        self.repo = repo

    def validar_sede(self, sede_id: Optional[str]) -> tuple[str, SedeValidada]:
        if not sede_id:
            raise ValueError("El parámetro sedeId es obligatorio")
        try:
            s = self.repo.obtener_por_id(sede_id)
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

        # Reglas del dominio
        if not s:
            return "La sede no existe", SedeValidada(sedeId=sede_id, existe=False, activa=False)
        if not s.esta_activa():
            return "La sede está inactiva", SedeValidada(sedeId=s.id, existe=True, activa=False)
        return "Sede válida", SedeValidada(sedeId=s.id, existe=True, activa=True)
    