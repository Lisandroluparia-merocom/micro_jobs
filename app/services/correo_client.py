import json
from typing import List, Optional, Sequence, Tuple

import httpx


class CorreoClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    async def enviar_correo(
        self,
        destinatario: str,
        asunto: str,
        mensaje: str,
        remitente: Optional[str] = None,
        adjuntos: Optional[Sequence[Tuple[str, str, str]]] = None,
    ) -> dict:
        """
        Envía un correo a través del micro de correo existente.

        adjuntos: lista de tuplas (nombre, contenido_base64, tipo_mime)
        """

        url = f"{self.base_url}/email/send"
        params = {
            "destinatario": destinatario,
            "asunto": asunto,
            "mensaje": mensaje,
        }

        if remitente:
            params["remitente"] = remitente

        if adjuntos:
            params["adjuntos"] = json.dumps(
                [
                    {"nombre": nombre, "contenido": contenido, "tipo": tipo}
                    for nombre, contenido, tipo in adjuntos
                ]
            )

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(url, params=params)
            response.raise_for_status()
            return response.json()
