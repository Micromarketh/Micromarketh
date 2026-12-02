# CAPA REPOSITORIO — pagos de ventas y pasarela simulada (HU-011)
# Sin lógica de negocio ni FastAPI.

import os
from typing import Optional
from domain.pago import Pago


class PagoRepository:

    def __init__(self):
        self._datos: list[Pago] = []
        self._siguiente: int = 88120

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def siguiente_id(self) -> str:
        nuevo = f"PAG-{self._siguiente}"
        self._siguiente += 1
        return nuevo

    def guardar(self, pago: Pago) -> Pago:
        self._datos.append(pago)
        return pago

    def aplicado_a(self, venta_id: str) -> float:
        return sum(p.aplicado for p in self._datos if p.venta_id == venta_id)


class PasarelaSimulada:
    """Simula la pasarela de pagos: las tarjetas terminadas en 0002 se rechazan."""

    def __init__(self):
        self._consecutivo = 500100

    def cobrar(self, tarjeta: Optional[str], monto: float) -> Optional[str]:
        if not tarjeta or tarjeta.endswith("0002"):
            return None                       # rechazada
        self._consecutivo += 1
        return f"AUT-{self._consecutivo}"     # código de autorización


# Instancias únicas compartidas
pago_repository = PagoRepository()
pasarela = PasarelaSimulada()