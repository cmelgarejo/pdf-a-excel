from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import documento_router, auth_router
from app.database import engine, Base, asegurar_columnas_faltantes
from app.core.config import settings
from app.core.inicializar import crear_admin_inicial
from app.routers.mapeocolumna_router import router as mapeocolumna_router

Base.metadata.create_all(bind=engine)
asegurar_columnas_faltantes()

# Crea el primer administrador si no hay ninguno. Sin esto el sistema saldría
# cerrado para siempre: hace falta un admin para crear usuarios y un usuario
# para ser admin.
crear_admin_inicial()

app = FastAPI(
    title="pdf-a-excel",
    description="API REST Enterprise con FastAPI",
    version="1.0.0"
)

# En desarrollo se acepta cualquier localhost: el frontend corre en un puerto
# que puede cambiar. En producción sólo los dominios de CORS_ORIGENES, y si
# esa variable está vacía no se acepta ningún origen externo — cerrado por
# omisión, en vez de caer en un wildcard silencioso.
_origenes = [o.strip() for o in settings.CORS_ORIGENES.split(",") if o.strip()]
_regex = r"http://localhost(:\d+)?" if settings.MODO_DESARROLLO else None

app.add_middleware(
    CORSMiddleware,
    allow_origins=_origenes,
    allow_origin_regex=_regex,
    allow_credentials=settings.MODO_DESARROLLO,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router, prefix="/api/v1")
app.include_router(documento_router.router, prefix="/api/v1")
app.include_router(mapeocolumna_router, prefix="/api/v1")

@app.get("/")
def root():
    return {"status": "ok", "app": "pdf-a-excel"}