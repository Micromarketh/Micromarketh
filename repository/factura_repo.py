# CAPA REPOSITORIO — facturas, devoluciones y proveedor tecnológico simulado (HU-012)
# Sin lógica de negocio ni FastAPI.

import os
import hashlib
from datetime import datetime
from typing import Optional
from domain.factura import Factura, Devolucion


class FacturaRepository:

    def __init__(self):
        self._facturas: list[Factura] = []
        self._devoluciones: list[Devolucion] = []
        self._siguiente_factura: int = 1245
        self._siguiente_devolucion: int = 1

    def verificar_conexion(self):
        # Simula la caída de la base de datos (caso de prueba 5)
        if os.getenv("SIMULAR_FALLA_BD") == "1":
            raise ConnectionError("Base de datos no disponible")

    def siguiente_factura_id(self, sede_id: str) -> str:
        nuevo = f"FE-{sede_id.replace('-', '')}-{self._siguiente_factura:06d}"
        self._siguiente_factura += 1
        return nuevo

    def guardar(self, factura: Factura) -> Factura:
        self._facturas.append(factura)
        return factura

    def por_venta(self, venta_id: str) -> Optional[Factura]:
        return next((f for f in self._facturas if f.venta_id == venta_id), None)

    def guardar_devolucion(self, venta_id: str, factura_id: str, producto_id: int,
                           cantidad: int, valor: float) -> Devolucion:
        d = Devolucion(f"CD-{self._siguiente_devolucion:06d}", venta_id, factura_id,
                       producto_id, cantidad, valor)
        self._devoluciones.append(d)
        self._siguiente_devolucion += 1
        return d

    def devuelto(self, venta_id: str, producto_id: int) -> int:
        return sum(d.cantidad for d in self._devoluciones
                   if d.venta_id == venta_id and d.producto_id == producto_id)


class ProveedorFacturacionSimulado:
    """Simula el proveedor tecnológico ante la DIAN. Devuelve el CUFE o None si no responde."""

    def enviar(self, factura: Factura) -> Optional[str]:
        if os.getenv("SIMULAR_FALLA_PROVEEDOR") == "1":
            return None
        semilla = f"{factura.id}|{factura.venta_id}|{factura.total}|{datetime.now().isoformat()}"
        return hashlib.sha384(semilla.encode()).hexdigest()


# Instancias únicas compartidas
factura_repository = FacturaRepository()
proveedor_facturacion = ProveedorFacturacionSimulado()