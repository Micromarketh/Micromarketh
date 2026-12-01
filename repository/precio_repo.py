# CAPA REPOSITORIO — historial de cambios de tarifa (HU-007)
# Sin lógica de negocio ni FastAPI.

import os
from domain.precio import CambioTarifa


class PrecioRepository:

    def __init__(self):
        self._historial: list[CambioTarifa] = []

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def registrar_cambio(self, cambio: CambioTarifa) -> CambioTarifa:
        self.verificar_conexion()
        self._historial.append(cambio)
        return cambio

    def historial_de(self, producto_id: str) -> list[CambioTarifa]:
        self.verificar_conexion()
        return [c for c in self._historial if c.productoId == producto_id]


# Instancia única compartida
precio_repository = PrecioRepository()