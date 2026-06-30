from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.controllers.nomina_controller import router as nomina_router

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(
    title="API Nómina UNAPEC-APAP",
    description=(
        "Servicio web para el intercambio de información de pagos de nómina "
        "entre la universidad **UNAPEC** y el banco **APAP**.\n\n"
        "## Cómo probar\n"
        "1. Abra **Swagger UI** en [/docs](/docs)\n"
        "2. Expanda `POST /api/nomina/generar-archivo`\n"
        "3. Pulse **Try it out**, pegue el JSON de ejemplo y ejecute\n\n"
        "También puede usar el formulario web en [/](/)."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.include_router(nomina_router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def pagina_principal():
    """Formulario web interactivo para pruebas rápidas."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health", tags=["Sistema"])
def health_check():
    return {"status": "ok", "servicio": "nomina-unapec-apap", "swagger": "/docs"}
