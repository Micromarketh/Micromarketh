# CAPA REPOSITORIO — promociones por sede (HU-031)
# Sin lógica de negocio ni FastAPI.

import os
from datetime import date
from typing import Optional
from domain.promocion import Promocion


class PromocionRepository:

    def __init__(self):
        self._datos: list[Promocion] = [
            # Arroz (producto 1) en promoción en SED-01: de $3.200 a $2.900
            Promocion("PRM-0031", 1, "SED-01", 2900, date(2026, 10, 1), date(2026, 12, 31)),
        ]

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def vigente(self, producto_id: int, sede_id: str, fecha: date) -> Optional[Promocion]:
        return next((p for p in self._datos
                     if p.producto_id == producto_id and p.vigente_en(sede_id, fecha)), None)


# Instancia única compartida
promocion_repository = PromocionRepository()