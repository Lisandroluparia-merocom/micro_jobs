import os

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.env import require_env
from app.models.mensaje import MensajeEntrada
from app.services.historia_manager import HistoriaManager
from app.services.proposal_client import ProposalMicroserviceClient
from app.services.erp_proxy_sync import ERPProxySincrono


router = APIRouter(prefix="/propuestas", tags=["Propuestas"])

URL_ERP = require_env("ERPDOLIBARR_URL")
ERP_API_KEY = os.getenv("ERPDOLIBARR_API_KEY")


class PropuestaResponse(BaseModel):
    respuesta: dict
    adjunto: str | None
    mensaje: str
    mode: str
    status: str
    reejecutar: bool


def procesar_propuesta_desde_historia(historia: dict) -> tuple[dict, str | None]:
    manager = HistoriaManager(historia)
    interpretacion = manager.crear_json_humano()

    prop_client = ProposalMicroserviceClient()
    resultado = prop_client.crear_proposal_desde_historia(interpretacion)

    if not resultado.get("success"):
        raise ValueError(resultado.get("error") or "No se pudo crear la propuesta en el ERP.")

    proposal_name = f"(PROV{resultado['proposal_id']})"
    erp = ERPProxySincrono(URL_ERP, ERP_API_KEY)
    try:
        response = erp.proposal_create_document(proposal_name)
        pdf_base64 = response.get("content_base64")
    finally:
        erp.close()

    return resultado, pdf_base64


@router.post(
    "",
    response_model=PropuestaResponse,
    summary="Crear propuesta ERP",
    description="Procesa la historia recibida, crea la propuesta en Dolibarr y devuelve el PDF en base64.",
)
def crear_propuesta(payload: MensajeEntrada) -> PropuestaResponse:
    if not payload.historia:
        raise HTTPException(status_code=400, detail="Debe proporcionar la historia del mensaje.")

    try:
        resultado, pdf_base64 = procesar_propuesta_desde_historia(payload.historia)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Error generando la propuesta: {exc}") from exc

    return PropuestaResponse(
        respuesta=resultado,
        adjunto=pdf_base64,
        mensaje="Propuesta creada correctamente en el ERP.",
        mode="online",
        status="completado",
        reejecutar=False,
    )
