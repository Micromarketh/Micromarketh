# CAPA API — roles y sedes de los usuarios (HU-025)
# Solo llama al servicio y arma la respuesta con el contrato estándar.

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from domain.rol import (RolCreate, AsignarRolRequest, AsignarSedeRequest,
                        RolResponse, UsuarioAcceso, PermisoValidado)
from repository.rol_repo import rol_repository
from repository.usuario_repo import usuario_repository
from repository.sede_repo import sede_repository
from service.sede_service import SedeService
from service.rol_service import (RolService, SinPermisoRoles, NoEncontrado,
                                 RolEnConflicto, SedeNoValida)
from service.auth_service import ServicioNoDisponible, TokenInvalido
from api.auth_router import Respuesta, error, obtener_token, service as auth_service

router = APIRouter(prefix="/api/v1/seguridad", tags=["Seguridad · Roles y sedes"])
service = RolService(rol_repository, usuario_repository, SedeService(sede_repository))

ERRORES = {
    ValueError: 400, TokenInvalido: 401, SinPermisoRoles: 403, NoEncontrado: 404,
    RolEnConflicto: 409, SedeNoValida: 422, ServicioNoDisponible: 503,
}


def payload_del_token(token: Optional[str]) -> dict:
    if not token:
        raise TokenInvalido("Debe enviar el token")
    return auth_service.validar_token(token)


@router.post("/crear-nuevo-rol", response_model=Respuesta[RolResponse],
             status_code=status.HTTP_201_CREATED, summary="Crear nuevo rol (Administrador)")
def crear_rol(datos: RolCreate, token: Optional[str] = Depends(obtener_token)):
    try:
        rol = payload_del_token(token)["rol"]
        return Respuesta(codigo=201, mensaje="Rol creado correctamente",
                         datos=service.crear_rol(datos, rol))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/asignar-rol-a-usuario", response_model=Respuesta[UsuarioAcceso],
             summary="Asignar rol a usuario (Administrador)")
def asignar_rol(datos: AsignarRolRequest, token: Optional[str] = Depends(obtener_token)):
    try:
        rol = payload_del_token(token)["rol"]
        return Respuesta(mensaje="Rol asignado correctamente",
                         datos=service.asignar_rol(datos, rol))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.post("/asignar-sede-a-usuario", response_model=Respuesta[UsuarioAcceso],
             status_code=status.HTTP_201_CREATED, summary="Asignar sede a usuario (Administrador)")
def asignar_sede(datos: AsignarSedeRequest, token: Optional[str] = Depends(obtener_token)):
    try:
        rol = payload_del_token(token)["rol"]
        return Respuesta(codigo=201, mensaje="Sede asignada correctamente",
                         datos=service.asignar_sede(datos, rol))
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))


@router.get("/validar-permiso-y-rol", response_model=Respuesta[PermisoValidado],
            summary="Validar permiso y rol sobre un endpoint")
def validar_permiso(endpoint: str = Query(..., examples=["/api/v1/sedes/registrar-sede"]),
                    token: Optional[str] = Depends(obtener_token)):
    try:
        datos = service.validar_permiso(payload_del_token(token), endpoint)
        mensaje = "Permiso concedido" if datos.permitido else "Permiso denegado"
        return Respuesta(mensaje=mensaje, datos=datos)
    except tuple(ERRORES) as e:
        return error(ERRORES[type(e)], str(e))