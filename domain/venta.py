# CAPA DOMINIO — Ventas en caja (HU-010)
# No importa nada de FastAPI ni de base de datos.

from pydantic import BaseModel

ABIERTA = "ABIERTA"
CONFIRMADA = "CONFIRMADA"
ANULADA = "ANULADA"


# ── Entidad ───────────────────────────────────────────────────
class Venta:
    def __init__(self, id: str, sede_id: str, caja_id: str,
                 items: list[tuple[int, int, float]], pagado: float = 0, estado: str = ABIERTA):
        self.id = id
        self.sede_id = sede_id
        self.caja_id = caja_id
        self.items = items              # (producto_id, cantidad, precio unitario con descuento e IVA)
        self.pagado = pagado
        self.estado = estado
        self.lotes_afectados: list[tuple[str, int]] = []

    # REGLA: el total es la suma de cantidad × precio de cada ítem
    def total(self) -> float:
        return sum(cantidad * precio for _, cantidad, precio in self.items)

    # REGLA: solo se confirma si lo pagado cubre el total
    def pago_cubre_total(self) -> bool:
        return self.pagado >= self.total()


# ── Schema de SALIDA ──────────────────────────────────────────
class VentaResponse(BaseModel):
    ventaId: str
    sedeId:  str
    total:   float
    estado:  str