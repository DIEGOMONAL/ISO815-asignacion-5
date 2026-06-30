from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

EJEMPLO_EMPLEADO = {
    "cedula": "001-1234567-8",
    "numero_cuenta_apap": "12345678901234567890",
    "monto_pagar": 1500.50,
    "nombre_empleado": "PEREZ GOMEZ JUAN CARLOS",
    "fecha_aplicacion": "20250629",
    "codigo_concepto": "NOM01",
}


class EmpleadoNominaDTO(BaseModel):
    """DTO que representa un empleado en el intercambio UNAPEC-APAP."""

    model_config = ConfigDict(json_schema_extra={"example": EJEMPLO_EMPLEADO})

    cedula: str = Field(..., description="Cédula del empleado sin guiones", examples=["00112345678"])
    numero_cuenta_apap: str = Field(..., description="Número de cuenta APAP (20 dígitos)", examples=["12345678901234567890"])
    monto_pagar: Decimal = Field(..., description="Monto a pagar en pesos dominicanos", examples=[1500.50])
    nombre_empleado: str = Field(..., description="Apellidos y nombres del empleado", examples=["PEREZ GOMEZ JUAN CARLOS"])
    fecha_aplicacion: str = Field(..., description="Fecha de aplicación en formato AAAAMMDD", examples=["20250629"])
    codigo_concepto: str = Field(..., description="Código de concepto (ej: NOM01)", examples=["NOM01"])

    @field_validator("cedula")
    @classmethod
    def normalizar_cedula(cls, valor: str) -> str:
        return valor.replace("-", "").strip()

    @field_validator("fecha_aplicacion")
    @classmethod
    def validar_fecha(cls, valor: str) -> str:
        valor = valor.strip()
        if len(valor) != 8 or not valor.isdigit():
            raise ValueError("debe tener formato AAAAMMDD (8 dígitos numéricos)")
        return valor


class GenerarArchivoRequest(BaseModel):
    """Payload de entrada para generar el archivo de nómina."""

    model_config = ConfigDict(
        json_schema_extra={"example": {"empleados": [EJEMPLO_EMPLEADO]}}
    )

    empleados: list[EmpleadoNominaDTO] = Field(..., min_length=1)


class GenerarArchivoResponse(BaseModel):
    """Respuesta con el contenido del archivo generado."""

    total_registros: int
    contenido: str


class ParsearArchivoRequest(BaseModel):
    """Payload de entrada para parsear un archivo de nómina."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "contenido": (
                    "20011234567812345678901234567890000000000150050"
                    "PEREZ GOMEZ JUAN CARLOS                 20250629NOM01"
                )
            }
        }
    )

    contenido: str = Field(..., description="Contenido del archivo .txt de longitud fija")


class ParsearArchivoResponse(BaseModel):
    """Respuesta con la lista de empleados parseados."""

    total_registros: int
    empleados: list[EmpleadoNominaDTO]
