# CAPA REPOSITORIO — guardar y recuperar roles (HU-025)
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.rol import Rol


class RolRepository:

    def __init__(self):
        self._datos: list[Rol] = []
        self._seed()

    def _seed(self):
        """Roles iniciales del sistema."""
        self._datos = [
            Rol("ADMINISTRADOR", ["*"]),
            Rol("CAJERO", ["/api/v1/ventas", "/api/v1/productos", "/internal/sedes/validar-caja"]),
            Rol("BODEGUERO", ["/api/v1/inventario", "/api/v1/productos"]),
        ]

    def _verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def obtener_por_nombre(self, nombre: str) -> Optional[Rol]:
        self._verificar_conexion()
        return next((r for r in self._datos if r.nombre == nombre), None)

    def crear(self, nombre: str, permisos: list[str]) -> Rol:
        self._verificar_conexion()
        nuevo = Rol(nombre, permisos)
        self._datos.append(nuevo)
        return nuevo


# Instancia única compartida
rol_repository = RolRepository()
