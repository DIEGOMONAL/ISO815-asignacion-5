from decimal import Decimal, ROUND_HALF_UP

from app.exceptions.nomina_exceptions import NominaValidationError
from app.models.empleado import EmpleadoNominaDTO

# Constantes del layout bancario APAP (100 caracteres por registro)
LONGITUD_REGISTRO = 100
TIPO_REGISTRO_PAGO = "2"

# Cada tupla define (posición_inicial, longitud) según el layout APAP
POS_TIPO_REGISTRO = (1, 1)
POS_CEDULA = (2, 11)
POS_CUENTA_APAP = (13, 20)
POS_MONTO = (33, 15)
POS_NOMBRE = (48, 40)
POS_FECHA = (88, 8)
POS_CONCEPTO = (96, 5)


class NominaService:
    """Servicio de transformación JSON <-> archivo de longitud fija."""

    def generar_archivo(self, empleados: list[EmpleadoNominaDTO]) -> str:
        if not empleados:
            raise NominaValidationError("empleados", "La lista no puede estar vacía")

        lineas = [self._empleado_a_linea(empleado) for empleado in empleados]
        return "\n".join(lineas)

    def parsear_archivo(self, contenido: str) -> list[EmpleadoNominaDTO]:
        lineas = [linea for linea in contenido.splitlines() if linea.strip()]
        if not lineas:
            raise NominaValidationError("contenido", "El archivo no contiene registros")

        return [self._linea_a_empleado(linea, indice) for indice, linea in enumerate(lineas, start=1)]

    def _empleado_a_linea(self, empleado: EmpleadoNominaDTO) -> str:
        self._validar_empleado(empleado)

        tipo_registro = self._formatear_numerico(TIPO_REGISTRO_PAGO, POS_TIPO_REGISTRO[1])
        cedula = self._formatear_alfanumerico(empleado.cedula, POS_CEDULA[1])
        cuenta = self._formatear_numerico(empleado.numero_cuenta_apap, POS_CUENTA_APAP[1])
        monto = self._formatear_monto(empleado.monto_pagar)
        nombre = self._formatear_alfanumerico(empleado.nombre_empleado, POS_NOMBRE[1])
        fecha = self._formatear_numerico(empleado.fecha_aplicacion, POS_FECHA[1])
        concepto = self._formatear_alfanumerico(empleado.codigo_concepto, POS_CONCEPTO[1])

        linea = tipo_registro + cedula + cuenta + monto + nombre + fecha + concepto

        if len(linea) != LONGITUD_REGISTRO:
            raise NominaValidationError(
                "registro",
                f"La línea generada no tiene {LONGITUD_REGISTRO} caracteres (tiene {len(linea)})",
            )

        return linea

    def _linea_a_empleado(self, linea: str, numero_linea: int) -> EmpleadoNominaDTO:
        if len(linea) != LONGITUD_REGISTRO:
            raise NominaValidationError(
                f"linea_{numero_linea}",
                f"Cada registro debe tener exactamente {LONGITUD_REGISTRO} caracteres (tiene {len(linea)})",
            )

        tipo = self._extraer_campo(linea, POS_TIPO_REGISTRO)
        if tipo != TIPO_REGISTRO_PAGO:
            raise NominaValidationError(
                f"linea_{numero_linea}.tipo_registro",
                f"Se esperaba tipo de registro '{TIPO_REGISTRO_PAGO}', se recibió '{tipo}'",
            )

        cedula = self._extraer_campo(linea, POS_CEDULA).strip()
        cuenta = self._extraer_campo(linea, POS_CUENTA_APAP).lstrip("0") or "0"
        monto_centavos = self._extraer_campo(linea, POS_MONTO)
        monto = Decimal(monto_centavos) / Decimal("100")
        nombre = self._extraer_campo(linea, POS_NOMBRE).rstrip()
        fecha = self._extraer_campo(linea, POS_FECHA)
        concepto = self._extraer_campo(linea, POS_CONCEPTO).rstrip()

        return EmpleadoNominaDTO(
            cedula=cedula,
            numero_cuenta_apap=cuenta,
            monto_pagar=monto,
            nombre_empleado=nombre,
            fecha_aplicacion=fecha,
            codigo_concepto=concepto,
        )

    def _validar_empleado(self, empleado: EmpleadoNominaDTO) -> None:
        campos_obligatorios = {
            "cedula": empleado.cedula,
            "numero_cuenta_apap": empleado.numero_cuenta_apap,
            "nombre_empleado": empleado.nombre_empleado,
            "fecha_aplicacion": empleado.fecha_aplicacion,
            "codigo_concepto": empleado.codigo_concepto,
        }

        for campo, valor in campos_obligatorios.items():
            if valor is None or str(valor).strip() == "":
                raise NominaValidationError(campo, "Campo obligatorio faltante o vacío")

        if empleado.monto_pagar is None:
            raise NominaValidationError("monto_pagar", "Campo obligatorio faltante")

        if empleado.monto_pagar < 0:
            raise NominaValidationError("monto_pagar", "El monto no puede ser negativo")

        if len(empleado.cedula) > POS_CEDULA[1]:
            raise NominaValidationError(
                "cedula",
                f"La cédula no puede exceder {POS_CEDULA[1]} caracteres",
            )

        if not empleado.numero_cuenta_apap.isdigit():
            raise NominaValidationError("numero_cuenta_apap", "Debe contener solo dígitos")

        if len(empleado.numero_cuenta_apap) > POS_CUENTA_APAP[1]:
            raise NominaValidationError(
                "numero_cuenta_apap",
                f"La cuenta no puede exceder {POS_CUENTA_APAP[1]} dígitos",
            )

        if len(empleado.codigo_concepto) > POS_CONCEPTO[1]:
            raise NominaValidationError(
                "codigo_concepto",
                f"El código de concepto no puede exceder {POS_CONCEPTO[1]} caracteres",
            )

    @staticmethod
    def _formatear_alfanumerico(valor: str, longitud: int) -> str:
        """Justificación izquierda, relleno con espacios a la derecha. Trunca si excede."""
        texto = str(valor).strip()
        if len(texto) > longitud:
            texto = texto[:longitud]
        return texto.ljust(longitud)

    @staticmethod
    def _formatear_numerico(valor: str, longitud: int) -> str:
        """Justificación derecha, relleno con ceros a la izquierda."""
        texto = "".join(c for c in str(valor).strip() if c.isdigit())
        if not texto:
            raise NominaValidationError("campo_numerico", f"Valor numérico inválido: '{valor}'")
        if len(texto) > longitud:
            raise NominaValidationError(
                "campo_numerico",
                f"El valor '{valor}' excede la longitud máxima de {longitud} dígitos",
            )
        return texto.zfill(longitud)

    def _formatear_monto(self, monto: Decimal) -> str:
        """Convierte monto decimal a entero de centavos con 15 dígitos."""
        centavos = int((monto * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        return str(centavos).zfill(POS_MONTO[1])

    @staticmethod
    def _extraer_campo(linea: str, posicion: tuple[int, int]) -> str:
        inicio, longitud = posicion
        return linea[inicio - 1 : inicio - 1 + longitud]
