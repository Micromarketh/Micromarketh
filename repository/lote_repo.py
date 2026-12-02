# CAPA REPOSITORIO — guardar y recuperar lotes (HU-016)
# Sin lógica de negocio ni FastAPI.

import os
from datetime import date
from typing import Optional
from domain.lote import Lote


class LoteRepository:

    def __init__(self):
        self._datos: list[Lote] = []
        self._siguiente: int = 1
        self._seed()

    def _seed(self):
        """Lotes de ejemplo (el arroz PRD-00001 tiene dos lotes para probar FEFO)."""
        self._datos = [
            Lote("LOT-00001", 1, "SED-01", "L2701A", 50, date(2027, 1, 15)),
            Lote("LOT-00002", 1, "SED-01", "L2612B", 30, date(2026, 12, 20)),
            # Lote ya vencido (para probar la baja como merma)
            Lote("LOT-00003", 2, "SED-01", "L2611V", 10, date(2026, 11, 25)),
        ]
        self._siguiente = 4

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def todos(self) -> list[Lote]:
        return self._datos.copy()

    def obtener_por_id(self, lote_id: str) -> Optional[Lote]:
        return next((l for l in self._datos if l.id == lote_id), None)

    def por_producto(self, producto_id: int, sede_id: Optional[str] = None) -> list[Lote]:
        return [l for l in self._datos
                if l.producto_id == producto_id and (sede_id is None or l.sede_id == sede_id)]

    def crear(self, producto_id: int, sede_id: str, numero: str,
              cantidad: int, fecha_vencimiento: date) -> Lote:
        nuevo = Lote(f"LOT-{self._siguiente:05d}", producto_id, sede_id, numero,
                     cantidad, fecha_vencimiento)
        self._datos.append(nuevo)
        self._siguiente += 1
        return nuevo


# Instancia única compartida
lote_repository = LoteRepository()