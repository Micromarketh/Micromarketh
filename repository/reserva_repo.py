# CAPA REPOSITORIO — unidades reservadas para traslados (HU-015)
# Simulado: las reservas reales llegan con HU-018 (traslados).

import os


class ReservaRepository:

    def __init__(self):
        # (productoId numérico, sedeId) -> unidades reservadas
        self._reservas: dict[tuple[int, str], int] = {(1, "SED-01"): 20}

    def verificar_conexion(self):
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def reservado(self, producto_id: int, sede_id: str) -> int:
        return self._reservas.get((producto_id, sede_id), 0)


# Instancia única compartida
reserva_repository = ReservaRepository()