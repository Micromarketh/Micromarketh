# CAPA REPOSITORIO — turnos de caja (HU-013)
# Sin lógica de negocio ni FastAPI.

import os
from datetime import date, datetime
from typing import Optional
from domain.turno import Turno


class TurnoRepository:

    def __init__(self):
        # CAJ-0412 ya tiene un turno ABIERTO (coincide con su dato en caja_repo)
        self._datos: list[Turno] = [
            Turno("TUR-20261201-0412", "CAJ-0412", "jperez", 150000,
                  apertura=datetime(2026, 12, 1, 7, 0)),
        ]

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def turno_abierto(self, caja_id: str) -> Optional[Turno]:
        return next((t for t in self._datos
                     if t.caja_id == caja_id and t.esta_abierto()), None)

    def siguiente_id(self, caja_id: str) -> str:
        base = f"TUR-{date.today():%Y%m%d}-{caja_id.split('-')[-1]}"
        repetidos = sum(1 for t in self._datos if t.id.startswith(base))
        return base if repetidos == 0 else f"{base}-{repetidos + 1}"

    def guardar(self, turno: Turno) -> Turno:
        self._datos.append(turno)
        return turno

    def por_caja(self, caja_id: str) -> list[Turno]:
        return sorted((t for t in self._datos if t.caja_id == caja_id),
                      key=lambda t: t.apertura, reverse=True)


# Instancia única compartida
turno_repository = TurnoRepository()