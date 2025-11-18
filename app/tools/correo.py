from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.env import require_env
from app.models.email import EnviarCorreoRequest
from app.services.correo_client import CorreoClient


router = APIRouter(prefix="/correo", tags=["Correo"])

URL_CORREO = require_env("URL_CORREO")


class CorreoResponse(BaseModel):
    respuesta: dict
    mensaje: str
    mode: str
    status: str
    reejecutar: bool


@router.post(
    "/enviar",
    response_model=CorreoResponse,
    summary="Enviar correo",
    description="Utiliza el micro de correo existente para enviar un email, con soporte de adjuntos base64.",
)
async def enviar_correo(payload: EnviarCorreoRequest) -> CorreoResponse:
    if not payload.destinatario or not payload.asunto or not payload.mensaje:
        raise HTTPException(status_code=400, detail="Faltan campos obligatorios (destinatario, asunto o mensaje).")

    adjuntos = [
        (adj.nombre, adj.contenido_base64, adj.tipo_mime)
        for adj in payload.adjuntos
    ]

    correo_cli = CorreoClient(URL_CORREO)

    try:
        resultado = await correo_cli.enviar_correo(
            destinatario=payload.destinatario,
            asunto=payload.asunto,
            mensaje=payload.mensaje,
            adjuntos=adjuntos,
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"No se pudo enviar el correo: {exc}") from exc

    if not resultado.get("success", True):
        raise HTTPException(status_code=502, detail=resultado)

    return CorreoResponse(
        respuesta=resultado,
        mensaje="Correo enviado correctamente.",
        mode="online",
        status="completado",
        reejecutar=False,
    )
