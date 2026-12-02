# CAPA REPOSITORIO — guardar y recuperar cajas POS (HU-002, HU-034)
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.caja import Caja


class CajaRepository:

    def __init__(self):
        self._datos: list[Caja] = []
        self._siguiente: int = 1
        self._seed()

    def _seed(self):
        """Cajas de ejemplo."""
        self._datos = [
            # CAJ-0412 simula un turno ABIERTO (caso de prueba 4 de HU-002)
            Caja("CAJ-0412", "SED-04", "ACTIVA", 1500000, "CAJA-02", "POS-SN-1001",
                 turno_abierto=True),
            Caja("CAJ-0101", "SED-01", "ACTIVA", 2000000, "CAJA-01", "POS-SN-1002"),
            Caja("CAJ-0102", "SED-01", "BLOQUEADA", 2000000, "CAJA-02", "POS-SN-1003"),
        ]
        self._siguiente = 413

    def _verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def obtener_por_id(self, caja_id: str) -> Optional[Caja]:
        self._verificar_conexion()
        return next((c for c in self._datos if c.id == caja_id), None)

    def obtener_por_sede(self, sede_id: str) -> list[Caja]:
        self._verificar_conexion()
        return [c for c in self._datos if c.sede_id == sede_id]

    def obtener_por_codigo_en_sede(self, sede_id: str, codigo: str) -> Optional[Caja]:
        self._verificar_conexion()
        return next((c for c in self._datos
                     if c.sede_id == sede_id and c.codigo == codigo), None)

    def crear(self, sede_id: str, codigo: str, serial: str, tope_efectivo: int) -> Caja:
        self._verificar_conexion()
        nueva = Caja(f"CAJ-{self._siguiente:04d}", sede_id, "ACTIVA",
                     tope_efectivo, codigo, serial)
        self._datos.append(nueva)
        self._siguiente += 1
        return nueva


# Instancia única compartida
caja_repository = CajaRepository()