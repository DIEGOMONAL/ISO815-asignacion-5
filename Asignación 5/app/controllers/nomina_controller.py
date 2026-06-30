from fastapi import APIRouter, HTTPException, Response

from app.exceptions.nomina_exceptions import NominaValidationError
from app.models.empleado import (
    GenerarArchivoRequest,
    GenerarArchivoResponse,
    ParsearArchivoRequest,
    ParsearArchivoResponse,
)
from app.services.nomina_service import NominaService

router = APIRouter(prefix="/api/nomina", tags=["Nómina UNAPEC-APAP"])
nomina_service = NominaService()


@router.post(
    "/generar-archivo",
    response_model=GenerarArchivoResponse,
    summary="Genera archivo de nómina en formato de longitud fija",
)
def generar_archivo(request: GenerarArchivoRequest) -> GenerarArchivoResponse:
    """
    Recibe una lista de empleados en JSON y retorna el contenido del archivo .txt
    formateado según el layout bancario APAP (100 caracteres por registro).
    """
    try:
        contenido = nomina_service.generar_archivo(request.empleados)
        return GenerarArchivoResponse(
            total_registros=len(request.empleados),
            contenido=contenido,
        )
    except NominaValidationError as error:
        raise HTTPException(status_code=400, detail={"campo": error.campo, "mensaje": error.mensaje})


@router.post(
    "/generar-archivo/descargar",
    summary="Genera y descarga el archivo .txt de nómina",
)
def descargar_archivo(request: GenerarArchivoRequest) -> Response:
    """Igual que generar-archivo, pero retorna el archivo como descarga directa."""
    try:
        contenido = nomina_service.generar_archivo(request.empleados)
        return Response(
            content=contenido,
            media_type="text/plain",
            headers={"Content-Disposition": 'attachment; filename="nomina_apap.txt"'},
        )
    except NominaValidationError as error:
        raise HTTPException(status_code=400, detail={"campo": error.campo, "mensaje": error.mensaje})


@router.post(
    "/parsear-archivo",
    response_model=ParsearArchivoResponse,
    summary="Parsea un archivo de nómina de longitud fija a JSON",
)
def parsear_archivo(request: ParsearArchivoRequest) -> ParsearArchivoResponse:
    """
    Recibe el contenido de un archivo .txt y lo transforma en una lista de empleados JSON.
    """
    try:
        empleados = nomina_service.parsear_archivo(request.contenido)
        return ParsearArchivoResponse(
            total_registros=len(empleados),
            empleados=empleados,
        )
    except NominaValidationError as error:
        raise HTTPException(status_code=400, detail={"campo": error.campo, "mensaje": error.mensaje})
