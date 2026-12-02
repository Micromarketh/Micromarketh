# CAPA REPOSITORIO — proveedores y órdenes de entrada (HU-021)
# Sin lógica de negocio ni FastAPI.

import os
from datetime import date
from typing import Optional
from domain.compra import Proveedor, OrdenEntrada


class CompraRepository:

    def __init__(self):
        self._proveedores: dict[str, Proveedor] = {
            "900123456-7": Proveedor("900123456-7", "Distribuidora Andina S.A.S."),
            "800555111-2": Proveedor("800555111-2", "Lácteos del Valle", "INACTIVO"),
        }
        # Orden de ejemplo cuyo lote LOT-00001 ya vendió unidades (recibió 80, quedan 50)
        self._ordenes: list[OrdenEntrada] = [
            OrdenEntrada("OE-2026-0900", "900123456-7", "FV-5400", "SED-01",
                         {"LOT-00001": 80}, date(2026, 11, 20)),
        ]
        self._siguiente: int = 981

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def obtener_proveedor(self, nit: str) -> Optional[Proveedor]:
        return self._proveedores.get(nit)

    def factura_registrada(self, nit: str, factura: str) -> bool:
        return any(o.proveedor_nit == nit and o.factura == factura and o.estado != "ANULADA"
                   for o in self._ordenes)

    def siguiente_id(self) -> str:
        nuevo = f"OE-{date.today().year}-{self._siguiente:04d}"
        self._siguiente += 1
        return nuevo

    def guardar(self, orden: OrdenEntrada) -> OrdenEntrada:
        self._ordenes.append(orden)
        return orden

    def obtener_orden(self, orden_id: str) -> Optional[OrdenEntrada]:
        return next((o for o in self._ordenes if o.id == orden_id), None)

    def historial(self, nit: Optional[str] = None) -> list[OrdenEntrada]:
        return [o for o in self._ordenes if nit is None or o.proveedor_nit == nit]


# Instancia única compartida
compra_repository = CompraRepository()