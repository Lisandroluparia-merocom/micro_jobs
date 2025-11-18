from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.forecast_runner import ejecucion_forecast


router = APIRouter(prefix="/forecast", tags=["Forecast"])


class ForecastRequest(BaseModel):
    fecha: Optional[str] = Field(None, description="Fecha en formato YYYY-MM-DD. Si no se indica se usa hoy.")


class ForecastResponse(BaseModel):
    fecha: str
    respuesta: str
    mode: str
    status: str
    reejecutar: bool


@router.post(
    "",
    response_model=ForecastResponse,
    summary="Lanzar forecast",
    description="Inicia la generación del forecast y devuelve el estado de la ejecución.",
)
def run_forecast(payload: ForecastRequest) -> ForecastResponse:
    fecha = payload.fecha or date.today().isoformat()
    try:
        ejecucion_forecast(fecha)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ForecastResponse(
        fecha=fecha,
        respuesta="Se ha iniciado la generación de forecast y se enviará al workflow.",
        mode="workflow",
        status="completado",
        reejecutar=False,
    )
