# CAPA REPOSITORIO — guardar y recuperar sedes
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.sede import Sede


class SedeRepository:

    def __init__(self):
        self._datos: list[Sede] = []
        self._seed()

    def _seed(self):
        """Sedes de ejemplo de la cadena."""
        self._datos = [
            Sede("SED-01", "Sede Centro"),
            Sede("SED-02", "Sede Cabecera"),
            Sede("SED-03", "Sede Floridablanca"),
            Sede("SED-04", "Sede Girón"),
            Sede("SED-05", "Sede Piedecuesta", "INACTIVA"),
        ]

    def _verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def obtener_por_id(self, sede_id: str) -> Optional[Sede]:
        self._verificar_conexion()
        return next((s for s in self._datos if s.id == sede_id), None)


# Instancia única compartida
sede_repository = SedeRepository()