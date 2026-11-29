# CAPA REPOSITORIO — guardar y recuperar cajas
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.caja import Caja


class CajaRepository:

    def __init__(self):
        self._datos: list[Caja] = []
        self._seed()

    def _seed(self):
        """Cajas de ejemplo (el tope de efectivo es el de su sede)."""
        self._datos = [
            Caja("CAJ-0412", "SED-04", "ACTIVA",    1500000),
            Caja("CAJ-0101", "SED-01", "ACTIVA",    1000000),
            Caja("CAJ-0102", "SED-01", "BLOQUEADA", 1000000),
            Caja("CAJ-0201", "SED-02", "INACTIVA",  1200000),
        ]

    def _verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def obtener_por_id(self, caja_id: str) -> Optional[Caja]:
        self._verificar_conexion()
        return next((c for c in self._datos if c.id == caja_id), None)


# Instancia única compartida
caja_repository = CajaRepository()