from fastapi import FastAPI
from api.router import router as product_router
from api.auth_router import router as auth_router
from api.seguridad_interna_router import router as seguridad_interna_router
from api.sedes_interna_router import router as sedes_interna_router
from api.sedes_router import router as sedes_router
from api.roles_router import router as roles_router
from api.catalogo_router import router as catalogo_router
from api.catalogo_interna_router import router as catalogo_interna_router
from api.inventario_router import router as inventario_router
from api.inventario_interna_router import router as inventario_interna_router
from api.compras_router import router as compras_router
from api.traslados_router import router as traslados_router
from api.ventas_router import router as ventas_router
from api.precio_interna_router import router as precio_interna_router

app = FastAPI(
    title="Micromarket Web Service",
    version="1.0.0",
    description="Servicio web de la cadena de micromercados: catálogo, sedes, inventario y ventas. Arquitectura de cuatro capas (domain, repository, service, api).",
)

app.include_router(auth_router)
app.include_router(product_router)
app.include_router(seguridad_interna_router)
app.include_router(sedes_interna_router)
app.include_router(sedes_router)
app.include_router(roles_router)
app.include_router(catalogo_router)
app.include_router(catalogo_interna_router)
app.include_router(inventario_router)
app.include_router(inventario_interna_router)
app.include_router(compras_router)
app.include_router(traslados_router)
app.include_router(ventas_router)
app.include_router(precio_interna_router)


@app.get("/", summary="Inicio")
def inicio():
    return {"message": "¡API Micromarket funcionando! 🚀"}


@app.get("/health", summary="Health")
def health():
    return {"status": "ok"}