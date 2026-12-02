# CAPA API — Turnos de caja (HU-013) · MOD-03 Ventas y Facturación POS

from typing import Optional
from fastapi import APIRouter, Depends, Query
from api.auth_router import Respuesta, error, obtener_token, service as auth_service
from domain.turno import TurnoCreate, TurnoResponse, TurnoHistorial
from service.turno_service import turno_service, NoEncontrado, Conflicto, Prohibido

router = APIRouter(prefix="/api/v1/ventas", tags=["Ventas · Turnos de caja"])

ERRORES = {ValueError: 422, NoEncontrado: 404, Conflicto: 409, Prohibido: 403}
MSG_503 = "El servicio no está disponible en este momento. Intente más tarde"


def _sesion(token: str):
    """Valida el token con MOD-06 y devuelve (usuario, rol)."""
    payload = auth_service.validar_token(token)
    leer = payload.get if isinstance(payload, dict) else (lambda k: getattr(payload, k, None))
    return leer("usuario") or leer("sub"), leer("rol")


def _ejecutar(token: str, accion, mensaje: str, codigo: int = 200):
    try:
        usuario, rol = _sesion(token)
    except ConnectionError:
        return error(503, MSG_503)
    except Exception as e:
        return error(401, str(e) or "Token inválido o expirado")
    try:
        return Respuesta(codigo=codigo, mensaje=mensaje, datos=accion(usuario, rol))
    except ConnectionError:
        return error(503, MSG_503)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/abrir-turno-de-caja", status_code=201, response_model=Respuesta[TurnoResponse],
             summary="Abrir el turno de caja",
             description="El cajero autenticado abre un turno en una caja ACTIVA con su monto base. "
                         "Una caja solo puede tener un turno ABIERTO (RN-04).")
def abrir_turno(datos: TurnoCreate, token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: turno_service.abrir(datos, usuario, rol),
                     "Turno abierto correctamente", 201)


@router.get("/consultar-historial-de-turnos", response_model=Respuesta[list[TurnoHistorial]],
            summary="Consultar el historial de turnos de una caja")
def historial_turnos(cajaId: Optional[str] = Query(None, examples=["CAJ-0412"]),
                     token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: turno_service.historial(cajaId),
                     "Historial de turnos")


# ── HU-010: ventas en caja ────────────────────────────────────
from domain.venta import VentaResponse
from service.venta_service import venta_service


@router.put("/confirmar-venta", response_model=Respuesta[VentaResponse],
            summary="Confirmar una venta",
            description="Confirma la venta si la caja tiene turno ABIERTO (RN-04), lo pagado cubre "
                        "el total y hay stock vigente; descuenta el inventario con FEFO (RN-01).")
def confirmar_venta(ventaId: Optional[str] = Query(None, examples=["V-0001-000452"]),
                    token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: venta_service.confirmar(ventaId),
                     "Venta confirmada correctamente")


@router.get("/consultar-venta", response_model=Respuesta[VentaResponse],
            summary="Consultar una venta")
def consultar_venta(ventaId: Optional[str] = Query(None, examples=["V-0001-000452"]),
                    token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: venta_service.consultar(ventaId),
                     "Venta encontrada")


@router.delete("/anular-venta", response_model=Respuesta[VentaResponse],
               summary="Anular una venta (requiere rol Supervisor)",
               description="Anula una venta CONFIRMADA y restituye el stock a sus lotes.")
def anular_venta(ventaId: Optional[str] = Query(None, examples=["V-0001-000452"]),
                 token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: venta_service.anular(ventaId, rol),
                     "Venta anulada y stock restituido")


# ── HU-011: medio de pago de la venta ─────────────────────────
from domain.pago import PagoCreate, PagoResponse
from service.pago_service import pago_service, DatoInvalido, PagoRechazado

ERRORES.update({DatoInvalido: 400, PagoRechazado: 402})


@router.post("/registrar-metodo-de-pago", status_code=201,
             response_model=Respuesta[PagoResponse],
             summary="Registrar el medio de pago de la venta",
             description="Acepta EFECTIVO, TARJETA o MIXTO. Con tarjeta cobra en la pasarela y "
                         "guarda la autorización; con efectivo calcula el cambio. Informa el saldo "
                         "pendiente. (Pasarela simulada: las tarjetas terminadas en 0002 se rechazan.)")
def registrar_metodo_de_pago(datos: PagoCreate, token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: pago_service.registrar(datos),
                     "Pago registrado correctamente", 201)


# ── HU-012: factura electrónica y comprobante de devolución ───
from domain.factura import FacturaCreate, FacturaResponse, DevolucionCreate, DevolucionResponse
from service.factura_service import factura_service, ProveedorNoDisponible

ERRORES.update({ProveedorNoDisponible: 503})


@router.post("/generar-factura-electronica", status_code=201,
             response_model=Respuesta[FacturaResponse],
             summary="Generar la factura electrónica de una venta",
             description="Solo para ventas CONFIRMADAS y sin factura. Envía el documento al proveedor "
                         "tecnológico y guarda el CUFE. Si el proveedor no responde, queda PENDIENTE.")
def generar_factura(datos: FacturaCreate, token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: factura_service.generar(datos),
                     "Factura electrónica emitida", 201)


@router.post("/emitir-comprobante-de-devolucion-en-caja", status_code=201,
             response_model=Respuesta[DevolucionResponse],
             summary="Emitir el comprobante de devolución de un ítem",
             description="Solo para ventas con factura EMITIDA.")
def emitir_devolucion(datos: DevolucionCreate, token: str = Depends(obtener_token)):
    return _ejecutar(token, lambda usuario, rol: factura_service.devolver(datos),
                     "Comprobante de devolución emitido", 201)