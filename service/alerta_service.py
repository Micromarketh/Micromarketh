# CAPA SERVICIO — alertas de stock mínimo y vencimiento por sede (HU-019)
# No importa nada de FastAPI.

from datetime import date
from typing import Optional
from domain.lote import (AlertaStock, AlertaLote, AlertasSede,
                         STOCK_MINIMO, MARGEN_VENCIMIENTO)
from repository.lote_repo import LoteRepository
from repository.reserva_repo import ReservaRepository
from repository.product_repo import ProductoRepository
from repository.sede_repo import SedeRepository
from service.auth_service import ServicioNoDisponible


class SedeInexistente(Exception):
    """La sede no existe (404)."""


class AlertaService:

    def __init__(self, lotes: LoteRepository, reservas: ReservaRepository,
                 productos: ProductoRepository, sedes: SedeRepository):
        # Inyección de dependencias
        self.lotes = lotes
        self.reservas = reservas
        self.productos = productos
        self.sedes = sedes

    def alertas(self, sede_id: Optional[str]) -> AlertasSede:
        try:
            self.lotes.verificar_conexion()
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")
        if not sede_id:
            raise ValueError("El parámetro sedeId es obligatorio")
        if not self.sedes.obtener_por_id(sede_id):
            raise SedeInexistente("La sede no existe")

        # FUN-54: productos bajo stock mínimo en la sede (mayor faltante primero)
        stock = []
        for p in self.productos.obtener_todos():
            if not p.esta_activo():
                continue
            total = sum(l.cantidad for l in self.lotes.por_producto(p.id, sede_id) if l.disponible())
            disponible = total - min(self.reservas.reservado(p.id, sede_id), total)
            if disponible < STOCK_MINIMO:
                stock.append(AlertaStock(productoId=f"PRD-{p.id:05d}", nombre=p.nombre,
                                         disponible=disponible, minimo=STOCK_MINIMO,
                                         faltante=STOCK_MINIMO - disponible))
        stock.sort(key=lambda a: a.faltante, reverse=True)

        # FUN-56: lotes que vencen dentro del margen (fecha más próxima primero)
        hoy = date.today()
        lotes = [l for l in self.lotes.todos()
                 if l.sede_id == sede_id and l.estado == "ACTIVO"
                 and l.dias_para_vencer(hoy) <= MARGEN_VENCIMIENTO]
        lotes.sort(key=lambda l: l.fecha_vencimiento)
        vencimientos = [AlertaLote(loteId=l.id, productoId=f"PRD-{l.producto_id:05d}",
                                   numeroLote=l.numero, diasRestantes=l.dias_para_vencer(hoy))
                        for l in lotes]

        return AlertasSede(sedeId=sede_id, stockMinimo=stock, vencimientos=vencimientos)