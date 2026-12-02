# CAPA SERVICIO — precios, IVA y códigos de barras (HU-007)
# No importa nada de FastAPI.

from datetime import datetime
from domain.precio import (ActualizarTarifaRequest, AsignarCodigoRequest, PrecioResponse,
                           CambioTarifa, ProductoValidado, a_precio_response, producto_id)
from repository.product_repo import ProductoRepository
from repository.precio_repo import PrecioRepository
from service.auth_service import ServicioNoDisponible

ROL_ADMIN = "ADMINISTRADOR"


class PrecioNoEncontrado(Exception):
    """No existe un producto activo con ese código (404)."""


class SinPermisoTarifas(Exception):
    """El rol no puede cambiar tarifas (403)."""


class CodigoEnConflicto(Exception):
    """El código de barras ya está asignado (409)."""


class PrecioService:

    def __init__(self, productos: ProductoRepository, precios: PrecioRepository):
        # Inyección de dependencias
        self.productos = productos
        self.precios = precios

    # ── Ayudantes ─────────────────────────────────────────────
    def _conexion(self):
        try:
            self.precios.verificar_conexion()
        except ConnectionError:
            raise ServicioNoDisponible("El servicio no está disponible en este momento. Intente más tarde")

    def _producto_activo(self, id: int):
        p = self.productos.obtener_por_id(id)
        if not p or not p.esta_activo():
            raise PrecioNoEncontrado("No existe un producto activo con el identificador indicado")
        return p

    # ── FUN-21: consultar precio por código de barras ─────────
    def consultar_por_codigo(self, codigo: str) -> PrecioResponse:
        self._conexion()
        p = self.productos.obtener_por_codigo_barras(codigo)
        if not p or not p.esta_activo():   # solo productos ACTIVOS
            raise PrecioNoEncontrado("No existe un producto activo con el código indicado")
        return a_precio_response(p)

    # ── FUN-22: actualizar tarifa (solo Administrador, RN-08) ─
    def actualizar_tarifa(self, datos: ActualizarTarifaRequest, rol: str,
                          usuario: str) -> PrecioResponse:
        if rol != ROL_ADMIN:
            raise SinPermisoTarifas("No tiene permisos para actualizar tarifas")
        self._conexion()
        p = self._producto_activo(datos.productoId)
        # Todo cambio de tarifa queda en el historial
        self.precios.registrar_cambio(CambioTarifa(
            productoId=producto_id(p.id), precioAnterior=p.precio, precioNuevo=datos.precio,
            ivaAnterior=p.tasa_iva, ivaNuevo=datos.tasaIva, usuario=usuario,
            fecha=datetime.now(),
        ))
        p.precio, p.tasa_iva = datos.precio, datos.tasaIva
        return a_precio_response(p)

    # ── FUN-23: asignar código de barras ──────────────────────
    def asignar_codigo(self, datos: AsignarCodigoRequest, rol: str) -> PrecioResponse:
        if rol != ROL_ADMIN:
            raise SinPermisoTarifas("No tiene permisos para asignar códigos de barras")
        self._conexion()
        p = self._producto_activo(datos.productoId)
        otro = self.productos.obtener_por_codigo_barras(datos.codigoBarras)
        if otro and otro.id != p.id:   # RN-08: código único
            raise CodigoEnConflicto("El código de barras ya está asignado a otro producto")
        p.codigo_barras = datos.codigoBarras
        return a_precio_response(p)

    # ── Historial de cambios de tarifa ────────────────────────
    def historial(self, id: int) -> list[CambioTarifa]:
        self._conexion()
        p = self._producto_activo(id)
        return self.precios.historial_de(producto_id(p.id))
    
    # ── HU-037: validar producto (API interna) ────────────────
    def validar_producto(self, producto_id_txt) -> tuple[str, ProductoValidado]:
        if not producto_id_txt:
            raise ValueError("El parámetro productoId es obligatorio")
        self._conexion()
        try:
            numero = int(str(producto_id_txt).upper().replace("PRD-", ""))
        except ValueError:
            raise ValueError("El productoId debe tener el formato PRD-00000")
        p = self.productos.obtener_por_id(numero)
        pid = producto_id(numero)
        if not p:
            return "El producto no existe", ProductoValidado(
                productoId=pid, existe=False, activo=False)
        datos = ProductoValidado(productoId=pid, existe=True, activo=p.esta_activo(),
                                 nombre=p.nombre, categoria=p.categoria)
        mensaje = "Producto válido" if p.esta_activo() else "El producto está inactivo"
        return mensaje, datos