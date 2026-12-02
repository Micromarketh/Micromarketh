# CAPA REPOSITORIO — ventas en caja (HU-010)
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.venta import Venta


class VentaRepository:

    def __init__(self):
        self._datos: list[Venta] = [
            # Pagada por completo y con stock vigente (caso 1): 15 arroz × 3.250 = 48.750
            Venta("V-0001-000452", "SED-01", "CAJ-0101", [(1, 15, 3250)], pagado=48750),
            # La leche solo tiene un lote vencido (caso 3)
            Venta("V-0001-000453", "SED-01", "CAJ-0101", [(2, 3, 4500)], pagado=13500),
            # Lo pagado (40.000) no cubre el total (48.750) (caso 4)
            Venta("V-0001-000454", "SED-01", "CAJ-0101", [(1, 15, 3250)], pagado=40000),
                        # Ventas ya CONFIRMADAS del día, listas para facturar (HU-012)
            Venta("V-0001-000460", "SED-01", "CAJ-0101", [(1, 15, 3250)], pagado=48750,
                  estado="CONFIRMADA"),
            Venta("V-0001-000461", "SED-01", "CAJ-0101", [(3, 2, 5200)], pagado=10400,
                  estado="CONFIRMADA"),
        ]

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def obtener(self, venta_id: str) -> Optional[Venta]:
        return next((v for v in self._datos if v.id == venta_id), None)


# Instancia única compartida
venta_repository = VentaRepository()