# Pulpo Tools Micro

Microservicio FastAPI que expone como endpoints las tools empleadas por Pulpo. Cada herramienta se sirve desde un archivo independiente dentro de `app/tools` y reutiliza la lógica ya existente (forecast, similitud de productos, propuestas ERP y envío de correos).

## Estructura

```
app/
├── core/               # utilidades comunes (env vars)
├── models/             # esquemas compartidos
├── services/           # clientes/proxies reutilizados
├── tools/              # un archivo por tool + router FastAPI
└── main.py             # crea la aplicación e incluye los routers
```

## Variables de entorno

Todas las variables que Pulpo usaba para sus tools se listan en `.env`. Modifica sus valores según tu despliegue (URLs, API keys, timeouts, etc.). `python-dotenv` se encarga de cargarlas automáticamente al iniciar el micro.

## Instalación y ejecución local

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

La documentación interactiva queda disponible en `http://localhost:8000/docs`.

## Docker / Harbor

1. Ajusta `.env` con las URLs reales.
2. Construye y publica la imagen en Harbor:
   ```bash
   cd Merocom/Propio/micro_tools
   chmod +x instalar.sh
   ./instalar.sh
   ```
   El script construye la imagen, hace login en `alcazar:8077`, la etiqueta como `compai/micro-tools:latest`, la sube y ejecuta `docker compose up -d`.
3. Para desplegar manualmente:
   ```bash
   docker build -t alcazar:8077/compai/micro-tools:latest .
   docker push alcazar:8077/compai/micro-tools:latest
   docker compose up -d
   ```
4. El contenedor expone `http://localhost:7202`. Para actualizar, repite el build/push y reinicia `docker compose`.

## Endpoints

- `POST /forecast` – Lanza la tool de forecast.
- `POST /productos/similar` – Similitud de productos vía ProcessController.
- `POST /propuestas` – Crea la propuesta ERP y devuelve el PDF en base64.
- `POST /correo/enviar` – Envío directo de correos (adjuntos opcionales).
- `POST /enviar-propuesta` – Crea la propuesta y, opcionalmente, la envía por correo.
