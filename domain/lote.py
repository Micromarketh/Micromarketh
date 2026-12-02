# CAPA DOMINIO — Lotes, vencimientos y FEFO (HU-016)
# No importa nada de FastAPI ni de base de datos.

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


# ── Schemas de ENTRADA ────────────────────────────────────────
class LoteCreate(BaseModel):
    productoId:       str  = Field(..., examples=["PRD-00001"])
    sedeId:           str  = Field(..., examples=["SED-01"])
    numeroLote:       str  = Field(..., min_length=3, examples=["L2611A"])
    cantidad:         int  = Field(..., gt=0, examples=[120])
    fechaVencimiento: date = Field(..., examples=["2027-03-15"])


class DescontarFefoRequest(BaseModel):
    productoId: str = Field(..., examples=["PRD-00001"])
    sedeId:     str = Field(..., examples=["SED-01"])
    cantidad:   int = Field(..., gt=0, examples=[40])


# ── Schemas de SALIDA ─────────────────────────────────────────
class LoteResponse(BaseModel):
    loteId:           str
    productoId:       str
    sedeId:           str
    numeroLote:       str
    cantidad:         int
    fechaVencimiento: date
    estado:           str


class AlertaVencimiento(BaseModel):
    loteId:           str
    productoId:       str
    sedeId:           str
    numeroLote:       str
    cantidad:         int
    fechaVencimiento: date
    diasParaVencer:   int


class LoteAfectado(BaseModel):
    loteId:             str
    numeroLote:         str
    fechaVencimiento:   date
    cantidadDescontada: int


class DescuentoFefo(BaseModel):
    productoId:     str
    sedeId:         str
    cantidadTotal:  int
    lotesAfectados: list[LoteAfectado]


# ── Entidad del dominio ───────────────────────────────────────
class Lote:
    def __init__(self, id: str, producto_id: int, sede_id: str, numero: str,
                 cantidad: int, fecha_vencimiento: date, estado: str = "ACTIVO"):
        self.id = id
        self.producto_id = producto_id
        self.sede_id = sede_id
        self.numero = numero
        self.cantidad = cantidad
        self.fecha_vencimiento = fecha_vencimiento
        self.estado = estado

    def dias_para_vencer(self, hoy: Optional[date] = None) -> int:
        return (self.fecha_vencimiento - (hoy or date.today())).days

    # REGLA: un lote está vencido si su fecha ya pasó
    def esta_vencido(self, hoy: Optional[date] = None) -> bool:
        return self.dias_para_vencer(hoy) < 0

    # REGLA: solo se vende de lotes ACTIVOS, no vencidos y con unidades
    def disponible(self) -> bool:
        return self.estado == "ACTIVO" and not self.esta_vencido() and self.cantidad > 0

    def descontar(self, unidades: int):
        self.cantidad -= unidades
        if self.cantidad == 0:
            self.estado = "AGOTADO"

    # REGLA RN-02: un lote vencido solo puede darse de baja como merma
    def dar_de_baja(self):
        if not self.esta_vencido():
            raise PermissionError("El lote aún no está vencido")
        self.estado = "BAJA_MERMA"

    def to_response(self) -> dict:
        return {
            "loteId": self.id, "productoId": f"PRD-{self.producto_id:05d}",
            "sedeId": self.sede_id, "numeroLote": self.numero, "cantidad": self.cantidad,
            "fechaVencimiento": self.fecha_vencimiento, "estado": self.estado,
        }


# ── Servicio de dominio: AsignadorFEFO (RN-01) ────────────────
def asignar_fefo(lotes: list[Lote], cantidad: int) -> list[tuple[Lote, int]]:
    """Reparte la cantidad empezando por el lote que vence primero."""
    disponibles = sorted([l for l in lotes if l.disponible()],
                         key=lambda l: l.fecha_vencimiento)
    if sum(l.cantidad for l in disponibles) < cantidad:
        raise LookupError("Stock insuficiente para descontar la cantidad solicitada")
    asignacion, pendiente = [], cantidad
    for lote in disponibles:
        if pendiente == 0:
            break
        toma = min(lote.cantidad, pendiente)
        asignacion.append((lote, toma))
        pendiente -= toma
    return asignacion



# ── Schemas de SALIDA de stock (HU-015) ───────────────────────
STOCK_MINIMO = 50   # unidades mínimas por producto en la cadena


class StockSede(BaseModel):
    productoId: str
    sedeId:     str
    disponible: int
    reservado:  int
    total:      int


class StockConsolidado(BaseModel):
    productoId: str
    totalCadena: int
    sedes:      list[StockSede]


class ProductoBajoMinimo(BaseModel):
    productoId:  str
    nombre:      str
    stockActual: int
    stockMinimo: int
    faltante:    int


# ── Schemas de SALIDA de alertas (HU-019) ─────────────────────
MARGEN_VENCIMIENTO = 30   # días de anticipación para alertar


class AlertaStock(BaseModel):
    productoId: str
    nombre:     str
    disponible: int
    minimo:     int
    faltante:   int


class AlertaLote(BaseModel):
    loteId:        str
    productoId:    str
    numeroLote:    str
    diasRestantes: int


class AlertasSede(BaseModel):
    sedeId:       str
    stockMinimo:  list[AlertaStock]
    vencimientos: list[AlertaLote]



# ── HU-041: crear lotes al recibir una compra ─────────────────
from datetime import date as _date
from pydantic import BaseModel, Field


class ItemEntrada(BaseModel):
    productoId:       int   = Field(examples=[1])
    numeroLote:       str   = Field(examples=["L2801C"])
    cantidad:         int   = Field(examples=[40])
    fechaVencimiento: _date = Field(examples=["2027-06-30"])


class OrdenEntradaCreate(BaseModel):
    ordenEntradaId: str = Field(examples=["OE-2026-0981"])
    sedeId:         str = Field(examples=["SED-01"])
    items:          list[ItemEntrada]


class LotesEntradaResponse(BaseModel):
    ordenEntradaId: str
    lotesCreados:   list[str]


# ── HU-032: descontar stock con FEFO al confirmar una venta ───
class ItemVenta(BaseModel):
    productoId: int = Field(examples=[1])
    cantidad:   int = Field(examples=[35])


class VentaDescuento(BaseModel):
    ventaId: str = Field(examples=["V-0001-000452"])
    sedeId:  str = Field(examples=["SED-01"])
    items:   list[ItemVenta]


class LoteAfectado(BaseModel):
    loteId:   str
    cantidad: int


class DescuentoFefo(BaseModel):
    ventaId:        str
    lotesAfectados: list[LoteAfectado]
    estado:         str