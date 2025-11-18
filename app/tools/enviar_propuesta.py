from typing import Any, Dict

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.env import require_env
from app.services.correo_client import CorreoClient
from app.tools.propuesta import PropuestaResponse, procesar_propuesta_desde_historia


router = APIRouter(prefix="/enviar-propuesta", tags=["Enviar Propuesta"])

URL_CORREO = require_env("URL_CORREO")


class EnviarPropuestaRequest(BaseModel):
    historia: Dict[str, Any] = Field(..., description="Historia interpretativa para generar la propuesta.")
    destinatario: str = Field(..., description="Correo del destinatario.")
    asunto: str = Field(..., description="Asunto del correo.")
    mensaje: str = Field(..., description="Cuerpo del correo.")
    enviar_correo: bool = Field(default=True, description="Si es True, envía automáticamente el correo.")


class EnviarPropuestaResponse(BaseModel):
    respuesta: Dict[str, Any]
    mensaje: str
    mode: str
    status: str
    reejecutar: bool


@router.post(
    "",
    response_model=EnviarPropuestaResponse,
    summary="Crear y enviar propuesta",
    description="Combina la creación de la propuesta ERP con el envío automático del correo al cliente.",
)
async def crear_y_enviar_propuesta(payload: EnviarPropuestaRequest) -> EnviarPropuestaResponse:
    try:
        resultado_propuesta, pdf_base64 = procesar_propuesta_desde_historia(payload.historia)
    except ValueError as exc:
        return EnviarPropuestaResponse(
            respuesta={"error": str(exc)},
            mensaje="No se pudo crear la propuesta en el ERP.",
            mode="online",
            status="error",
            reejecutar=False,
        )
    except Exception as exc:  # noqa: BLE001
        return EnviarPropuestaResponse(
            respuesta={"error": str(exc)},
            mensaje="Error inesperado al crear la propuesta.",
            mode="online",
            status="error",
            reejecutar=False,
        )

    correo_resultado: Dict[str, Any] | str = "no enviado"
    status = "completado"
    mensaje = "Propuesta creada correctamente."

    if payload.enviar_correo:
        if not pdf_base64:
            return EnviarPropuestaResponse(
                respuesta={"propuesta": resultado_propuesta, "correo": "archivo no generado"},
                mensaje="Propuesta creada pero no se generó el PDF para enviar.",
                mode="online",
                status="warning",
                reejecutar=False,
            )

        correo_cli = CorreoClient(URL_CORREO)
        try:
            correo_resultado = await correo_cli.enviar_correo(
                destinatario=payload.destinatario,
                asunto=payload.asunto,
                mensaje=payload.mensaje,
                adjuntos=[("propuesta.pdf", pdf_base64, "application/pdf")],
            )
            mensaje = "Propuesta creada y enviada correctamente."
        except Exception as exc:  # noqa: BLE001
            correo_resultado = {"error": str(exc)}
            status = "warning"
            mensaje = "Propuesta creada pero el correo no se pudo enviar."

    return EnviarPropuestaResponse(
        respuesta={"propuesta": resultado_propuesta, "correo": correo_resultado},
        mensaje=mensaje,
        mode="online",
        status=status,
        reejecutar=False,
    )
