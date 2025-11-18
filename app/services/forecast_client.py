from typing import Optional

import httpx

from app.core.env import require_env


FORECAST_URL = require_env("FORECAST_URL")


def _float_env(var_name: str) -> Optional[float]:
    value = require_env(var_name)
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        raise RuntimeError(f"Invalid float value for {var_name}: {value}")


FORECAST_TIMEOUT_TOTAL = _float_env("FORECAST_TIMEOUT_TOTAL")
FORECAST_TIMEOUT_READ = _float_env("FORECAST_TIMEOUT_READ")


async def generar_forecast_minio(
    fecha: str,
    horizonte: Optional[int] = None,
    include_dashboard: Optional[bool] = None,
    include_alerts: Optional[bool] = None,
) -> dict:
    """
    Llama al endpoint /generate-forecast-minio para generar el forecast en MinIO.
    """

    url = f"{FORECAST_URL}/generate-forecast-minio"
    params = {"fecha": fecha}

    if horizonte is not None:
        params["horizonte"] = horizonte
    if include_dashboard is not None:
        params["include_dashboard"] = str(include_dashboard).lower()
    if include_alerts is not None:
        params["include_alerts"] = str(include_alerts).lower()

    timeout = httpx.Timeout(FORECAST_TIMEOUT_TOTAL, read=FORECAST_TIMEOUT_READ)

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(url, params=params)
        response.raise_for_status()
        return response.json()
