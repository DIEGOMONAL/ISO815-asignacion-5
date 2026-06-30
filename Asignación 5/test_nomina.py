"""Pruebas unitarias del servicio de nómina."""

from decimal import Decimal

from app.services.nomina_service import NominaService
from app.models.empleado import EmpleadoNominaDTO


def test_generar_y_parsear_registro():
    service = NominaService()
    empleado = EmpleadoNominaDTO(
        cedula="001-1234567-8",
        numero_cuenta_apap="12345678901234567890",
        monto_pagar=Decimal("1500.50"),
        nombre_empleado="PEREZ GOMEZ JUAN CARLOS DE LA CRUZ EXTRA",
        fecha_aplicacion="20250629",
        codigo_concepto="NOM01",
    )

    linea = service._empleado_a_linea(empleado)

    assert len(linea) == 100
    assert linea[0] == "2"
    assert linea[1:12] == "00112345678".ljust(11)
    assert linea[12:32] == "12345678901234567890"
    assert linea[32:47] == "000000000150050"
    assert linea[47:87] == "PEREZ GOMEZ JUAN CARLOS DE LA CRUZ EXTRA"[:40].ljust(40)
    assert linea[87:95] == "20250629"
    assert linea[95:100] == "NOM01"

    parseado = service._linea_a_empleado(linea, 1)
    assert parseado.cedula == "00112345678"
    assert parseado.monto_pagar == Decimal("1500.50")
    assert parseado.nombre_empleado == "PEREZ GOMEZ JUAN CARLOS DE LA CRUZ EXTRA"[:40].rstrip()

    print("Todas las pruebas pasaron correctamente.")
    print(f"Línea generada ({len(linea)} chars):")
    print(linea)


if __name__ == "__main__":
    test_generar_y_parsear_registro()
