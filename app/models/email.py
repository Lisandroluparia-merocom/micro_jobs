from typing import List

from pydantic import BaseModel, Field


class CorreoAdjunto(BaseModel):
    nombre: str = Field(..., description="Nombre del archivo adjunto, por ejemplo 'propuesta.pdf'.")
    contenido_base64: str = Field(..., description="Contenido base64 del archivo.")
    tipo_mime: str = Field(..., description="Tipo MIME, por ejemplo 'application/pdf'.")


class EnviarCorreoRequest(BaseModel):
    destinatario: str = Field(..., description="Dirección de correo del destinatario.")
    asunto: str = Field(..., description="Asunto del correo.")
    mensaje: str = Field(..., description="Cuerpo del correo en texto o HTML.")
    adjuntos: List[CorreoAdjunto] = Field(default_factory=list, description="Lista de adjuntos en formato Base64.")
