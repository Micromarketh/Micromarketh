# CAPA SERVICIO — registrar el medio de pago de la venta (HU-011)

from domain.pago import Pago, PagoCreate, PagoResponse, TIPOS_PAGO
from domain.venta import ABIERTA
from repository.pago_repo import pago_repository, pasarela
from repository.venta_repo import venta_repository
from service.turno_service import NoEncontrado, Conflicto


class DatoInvalido(Exception):      # 400
    pass


class PagoRechazado(Exception):     # 402
    pass


class PagoService:

    def __init__(self, repo=pago_repository, ventas=venta_repository, pasarela=pasarela):
        self.repo = repo
        self.ventas = ventas
        self.pasarela = pasarela

    def registrar(self, datos: PagoCreate) -> PagoResponse:
        # 1. Tipo de pago válido
        tipo = (datos.tipo or "").strip().upper()
        if tipo not in TIPOS_PAGO:
            raise DatoInvalido("Tipo de pago no válido. Use EFECTIVO, TARJETA o MIXTO")

        self.repo.verificar_conexion()

        # 2. La venta debe existir y estar ABIERTA
        venta = self.ventas.obtener(datos.ventaId)
        if not venta:
            raise NoEncontrado("La venta no existe")
        if venta.estado != ABIERTA:
            raise Conflicto(f"La venta ya está {venta.estado}")

        # 3. Montos según el tipo
        efectivo = datos.montoEfectivo if tipo in ("EFECTIVO", "MIXTO") else 0
        tarjeta = datos.montoTarjeta if tipo in ("TARJETA", "MIXTO") else 0
        if (tipo == "EFECTIVO" and efectivo <= 0) or (tipo == "TARJETA" and tarjeta <= 0) \
                or (tipo == "MIXTO" and (efectivo <= 0 or tarjeta <= 0)):
            raise ValueError("El monto del pago debe ser mayor que cero")

        saldo = venta.total() - self.repo.aplicado_a(venta.id)
        if saldo <= 0:
            raise Conflicto("La venta ya está pagada")
        if tarjeta > saldo:
            raise ValueError("El pago con tarjeta no puede superar el saldo pendiente")

        # 4. Tarjeta: cobrar en la pasarela (si la rechaza, no se registra nada)
        autorizacion = None
        if tarjeta > 0:
            autorizacion = self.pasarela.cobrar(datos.tarjeta, tarjeta)
            if not autorizacion:
                raise PagoRechazado("La pasarela rechazó el pago con tarjeta")

        # 5. Efectivo: calcular el cambio
        aplicado_efectivo = min(efectivo, saldo - tarjeta)
        cambio = efectivo - aplicado_efectivo
        aplicado = tarjeta + aplicado_efectivo

        pago = self.repo.guardar(Pago(self.repo.siguiente_id(), venta.id, tipo,
                                      efectivo + tarjeta, aplicado, cambio, autorizacion))
        venta.pagado = max(venta.pagado, self.repo.aplicado_a(venta.id))

        return PagoResponse(pagoId=pago.id, ventaId=venta.id, tipo=tipo,
                            recibido=pago.recibido, cambio=cambio,
                            saldoPendiente=saldo - aplicado)


# Instancia única compartida
pago_service = PagoService()