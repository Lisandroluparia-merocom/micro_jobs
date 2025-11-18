import asyncio
from datetime import date, datetime
import threading

from app.services.forecast_client import generar_forecast_minio
from app.services.orquestator import create_card
from app.core.env import require_env


TABLERO_OPERACIONES = require_env("TABLERO_OPERACIONES")
LISTA_NOTIFICACIONES = require_env("LISTA_NOTIFICACIONES")
SWIMLANE = require_env("SWIMLANE")


def _crear_tarea_wekan(mensaje: str) -> bool:
    """Crea una tarea en Wekan vía API REST (síncrono)."""
    create_card(
        board_id=TABLERO_OPERACIONES,
        title=mensaje,
        description="Informe de previsión de ventas",
        list_name=LISTA_NOTIFICACIONES,
        swimlane_name=SWIMLANE,
    )
    return True


async def _forecast_en_background(fecha: str) -> None:
    try:
        fecha_obj = datetime.fromisoformat(fecha)
    except ValueError:
        for fmt in ("%m-%Y", "%d-%m-%Y", "%d/%m/%Y"):
            try:
                fecha_obj = datetime.strptime(fecha, fmt)
                break
            except ValueError:
                continue
        else:
            fecha_obj = datetime.today()

    fecha_iso = fecha_obj.date().isoformat()
    resultado = await generar_forecast_minio(fecha_iso)

    try:
        fecha_dt = datetime.fromisoformat(fecha_iso)
        fecha_forecast = fecha_dt.strftime("%d de %B de %Y")
    except Exception:
        fecha_forecast = fecha_iso

    mensaje = (
        "Forecast generado\n"
        f"Fecha del forecast: {fecha_forecast}\n"
        f"Generado el: {date.today().strftime('%d de %B de %Y')}\n"
        f"Descargar Excel: {resultado['download_url']}"
    )

    _crear_tarea_wekan(mensaje)


def ejecucion_forecast(fecha: str) -> str:
    """Función síncrona que ejecuta la tarea asíncrona en un nuevo event loop."""

    def _lanzar_background() -> None:
        asyncio.run(_forecast_en_background(fecha))

    thread = threading.Thread(target=_lanzar_background, daemon=True)
    thread.start()
    return f"Procesamiento iniciado para {fecha}"
