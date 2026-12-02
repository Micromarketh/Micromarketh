# CAPA REPOSITORIO — traslados entre sedes (HU-018)
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.traslado import Traslado, EN_TRANSITO


class TrasladoRepository:

    def __init__(self):
        # Traslado de ejemplo ya despachado (para probar el caso 3)
        ejemplo = Traslado("TRS-00318", "SED-01", "SED-02", {1: 10})
        ejemplo.cambiar_estado(EN_TRANSITO)
        self._datos: list[Traslado] = [ejemplo]
        self._siguiente: int = 319

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def siguiente_id(self) -> str:
        nuevo = f"TRS-{self._siguiente:05d}"
        self._siguiente += 1
        return nuevo

    def guardar(self, traslado: Traslado) -> Traslado:
        self._datos.append(traslado)
        return traslado

    def obtener_por_id(self, traslado_id: str) -> Optional[Traslado]:
        return next((t for t in self._datos if t.id == traslado_id), None)

    def todos(self, sede_id: Optional[str] = None) -> list[Traslado]:
        return [t for t in self._datos
                if sede_id is None or sede_id in (t.origen, t.destino)]

    def reservado(self, producto_id: int, sede_id: str) -> int:
        """Unidades reservadas en una sede por traslados activos (no se pueden vender)."""
        return sum(t.items.get(producto_id, 0) for t in self._datos
                   if t.origen == sede_id and t.reserva_activa())


# Instancia única compartida
traslado_repository = TrasladoRepository()