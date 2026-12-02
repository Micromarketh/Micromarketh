# CAPA SERVICIO — precio vigente de un ítem escaneado (HU-031)

from datetime import date
from typing import Optional
from domain.promocion import PrecioVigente
from repository.product_repo import producto_repository
from repository.promocion_repo import promocion_repository


class NoEncontrado(Exception):
    pass


class PrecioVigenteService:

    def __init__(self, productos=producto_repository, promociones=promocion_repository):
        self.productos = productos
        self.promociones = promociones

    @staticmethod
    def _activo(producto) -> bool:
        valor = getattr(producto, "esta_activo", True)
        return valor() if callable(valor) else bool(valor)

    def obtener(self, codigo_barras: Optional[str], sede_id: Optional[str],
                fecha: Optional[str]) -> PrecioVigente:
        # 1. Validar parámetros
        if not codigo_barras:
            raise ValueError("El parámetro codigoBarras es obligatorio")
        if not sede_id:
            raise ValueError("El parámetro sedeId es obligatorio")
        try:
            dia = date.fromisoformat(fecha) if fecha else date.today()
        except ValueError:
            raise ValueError("La fecha debe tener el formato AAAA-MM-DD")

        # 2. Verificar la base de datos (caso 5)
        self.promociones.verificar_conexion()

        # 3. Buscar el producto activo
        producto = self.productos.obtener_por_codigo_barras(codigo_barras)
        if not producto or not self._activo(producto):
            raise NoEncontrado("Producto no encontrado")

        # 4. Aplicar la promoción vigente en la sede, si la hay
        promo = self.promociones.vigente(producto.id, sede_id, dia)
        return PrecioVigente(
            productoId=f"PRD-{producto.id:05d}",
            precio=producto.precio,
            tasaIVA=producto.tasa_iva,
            promocionId=promo.id if promo else None,
            precioAplicable=promo.precio if promo else producto.precio,
        )


# Instancia única compartida
precio_vigente_service = PrecioVigenteService()
