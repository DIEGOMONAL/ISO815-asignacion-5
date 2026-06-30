# API Nómina UNAPEC - APAP

Servicio REST que convierte JSON de empleados a archivo de texto de longitud fija (100 caracteres por registro) para el banco APAP.

## Ejecución en 3 pasos

**1.** Abra una terminal en esta carpeta e instale las dependencias:

```bash
pip install -r requirements.txt
```

**2.** Inicie el servidor:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

**3.** Abra en el navegador:

- **Formulario web:** http://127.0.0.1:8000
- **Swagger UI (probar API):** http://127.0.0.1:8000/docs

En Swagger, expanda `POST /api/nomina/generar-archivo`, pulse **Try it out**, use el JSON de ejemplo y ejecute.
