# CAPA SERVICIO — stock por sede, consolidado y stock mínimo (HU-015)
# No importa nada de FastAPI.

from typing import Optional
from domain.lote import (StockSede, StockConsolidado, ProductoBajoMinimo, STOCK_MINIMO)
from repository.lote_repo import LoteRepository
from repository.reserva_repo import ReservaRepository
from repository.product_repo import ProductoRepository
from repository.sede_repo import SedeRepository
from service.auth_service import ServicioNoDisponible


class ProductoInexistente(Exception):
    """El producto no existe (404)."""


class StockService:

    def __init__(self, lotes: LoteRepository, reservas: ReservaRepository,
                 productos: ProductoRepository, sedes: SedeRepository):
        # Inyección de dependencias
        self.lotes = lotes
        self.reservas = reservas
        self.productos = productos
        self.sedes = sedes

    # ── Ayudantes ─────────────────────────────────────────────
    def _conexion(self):
        try:
            self.reservas.verificar_conexion()
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

    def _producto(self, producto_id_txt: Optional[str]) -> int:
        if not producto_id_txt:
            raise ValueError("El parámetro productoId es obligatorio")
        try:
            numero = int(str(producto_id_txt).upper().replace("PRD-", ""))
        except ValueError:
            raise ValueError("El productoId debe tener el formato PRD-00000")
        if not self.productos.obtener_por_id(numero):
            raise ProductoInexistente("El producto no existe")
        return numero

    def _stock(self, numero: int, sede_id: str) -> StockSede:
        # RN-02: los lotes vencidos no cuentan como stock disponible
        total = sum(l.cantidad for l in self.lotes.por_producto(numero, sede_id) if l.disponible())
        reservado = min(self.reservas.reservado(numero, sede_id), total)
        return StockSede(productoId=f"PRD-{numero:05d}", sedeId=sede_id,
                         disponible=total - reservado, reservado=reservado, total=total)

    # ── FUN-51: stock por sede ────────────────────────────────
    def por_sede(self, producto_id_txt: Optional[str], sede_id: Optional[str]) -> StockSede:
        self._conexion()
        numero = self._producto(producto_id_txt)
        if not sede_id:
            raise ValueError("El parámetro sedeId es obligatorio")
        return self._stock(numero, sede_id)

    # ── FUN-53: consolidado de la cadena (solo sedes activas) ─
    def consolidado(self, producto_id_txt: Optional[str]) -> StockConsolidado:
        self._conexion()
        numero = self._producto(producto_id_txt)
        sedes = [self._stock(numero, s.id) for s in self.sedes.obtener_todos() if s.esta_activa()]
        return StockConsolidado(productoId=f"PRD-{numero:05d}",
                                totalCadena=sum(s.disponible for s in sedes), sedes=sedes)

    # ── FUN-54: productos bajo stock mínimo ───────────────────
    def bajo_minimo(self) -> list[ProductoBajoMinimo]:
        self._conexion()
        resultado = []
        for p in self.productos.obtener_todos():
            if not p.esta_activo():
                continue
            actual = self.consolidado(f"PRD-{p.id:05d}").totalCadena
            if actual < STOCK_MINIMO:
                resultado.append(ProductoBajoMinimo(
                    productoId=f"PRD-{p.id:05d}", nombre=p.nombre, stockActual=actual,
                    stockMinimo=STOCK_MINIMO, faltante=STOCK_MINIMO - actual))
        return resultado