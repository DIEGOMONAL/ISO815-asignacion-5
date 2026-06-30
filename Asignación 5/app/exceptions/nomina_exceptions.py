class NominaValidationError(Exception):
    """Error de validación en los datos de nómina."""

    def __init__(self, campo: str, mensaje: str):
        self.campo = campo
        self.mensaje = mensaje
        super().__init__(f"{campo}: {mensaje}")
