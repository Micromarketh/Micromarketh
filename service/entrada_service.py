# CAPA SERVICIO — crear lotes al recibir una compra (HU-041)
# Valida todos los ítems antes de crear (todo o nada).

from datetime import date
from domain.lote import OrdenEntradaCreate, LotesEntradaResponse
from repository.lote_repo import lote_repository


class EntradaService:

    def __init__(self, repo=lote_repository):
        self.repo = repo

    def crear_lotes_entrada(self, orden: OrdenEntradaCreate) -> LotesEntradaResponse:
        if not orden.items:
            raise ValueError("La orden de entrada debe tener al menos un ítem")

        # 1. Validar TODOS los ítems antes de crear (todo o nada)
        hoy = date.today()
        for item in orden.items:
            if item.cantidad <= 0:
                raise ValueError("La cantidad de cada lote debe ser mayor que cero")
            if item.fechaVencimiento <= hoy:
                raise ValueError("La fecha de vencimiento debe ser posterior a la fecha actual")

        # 2. Verificar la base de datos (caso 5)
        self.repo.verificar_conexion()

        # 3. Crear cada lote ACTIVO asociado a la orden (trazabilidad)
        creados = []
        for item in orden.items:
            lote = self.repo.crear(item.productoId, orden.sedeId, item.numeroLote,
                                   item.cantidad, item.fechaVencimiento)
            lote.orden_entrada_id = orden.ordenEntradaId
            creados.append(lote.id)

        return LotesEntradaResponse(ordenEntradaId=orden.ordenEntradaId,
                                    lotesCreados=creados)


# Instancia única compartida
entrada_service = EntradaService()
