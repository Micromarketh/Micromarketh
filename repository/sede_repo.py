# CAPA REPOSITORIO — guardar y recuperar sedes (HU-001, HU-054)
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.sede import Sede


class SedeRepository:

    def __init__(self):
        self._datos: list[Sede] = []
        self._siguiente: int = 1
        self._seed()

    def _seed(self):
        """Sedes de ejemplo de la cadena."""
        self._datos = [
            Sede("SED-01", "BGA-01", "Micromarket Centro", "Calle 35 # 15-20", "Bucaramanga"),
            # SED-02 simula un traslado EN TRÁNSITO (caso de prueba 4)
            Sede("SED-02", "BGA-02", "Micromarket Cabecera", "Cra 33 # 48-10", "Bucaramanga",
                 traslados_pendientes=True),
            Sede("SED-03", "FLO-01", "Micromarket Floridablanca", "Av. Florida # 8-30", "Floridablanca"),
            Sede("SED-04", "GIR-01", "Micromarket Girón", "Calle 30 # 25-12", "Girón"),
            Sede("SED-05", "PIE-01", "Micromarket Piedecuesta", "Cra 6 # 9-40", "Piedecuesta",
                 estado="INACTIVA"),
        ]
        self._siguiente = 6

    def _verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    # ── Consultas ─────────────────────────────────────────────
    def obtener_todos(self) -> list[Sede]:
        self._verificar_conexion()
        return self._datos.copy()

    def obtener_por_id(self, sede_id: str) -> Optional[Sede]:
        self._verificar_conexion()
        return next((s for s in self._datos if s.id == sede_id), None)

    def obtener_por_codigo(self, codigo: str) -> Optional[Sede]:
        self._verificar_conexion()
        return next((s for s in self._datos if s.codigo == codigo), None)

    # ── Escritura ─────────────────────────────────────────────
    def crear(self, codigo: str, nombre: str, direccion: str, ciudad: str) -> Sede:
        self._verificar_conexion()
        nueva = Sede(f"SED-{self._siguiente:02d}", codigo, nombre, direccion, ciudad)
        self._datos.append(nueva)
        self._siguiente += 1
        return nueva

    def actualizar(self, sede_id: str, codigo: str, nombre: str,
                   direccion: str, ciudad: str) -> Optional[Sede]:
        self._verificar_conexion()
        s = self.obtener_por_id(sede_id)
        if not s:
            return None
        s.codigo, s.nombre, s.direccion, s.ciudad = codigo, nombre, direccion, ciudad
        return s


# Instancia única compartida
sede_repository = SedeRepository()
