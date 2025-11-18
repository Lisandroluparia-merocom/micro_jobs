from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MensajeEntrada(BaseModel):
    job_id: Optional[str] = Field(None, description="ID único del proceso o conversación")
    remitente: Optional[str] = None
    destino: Optional[str] = None
    asunto: Optional[str] = None
    mensaje: str = Field(..., description="Contenido del mensaje")
    estado: Optional[List[str]] = None
    accion: Optional[List[str]] = None
    historial: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    historia: Optional[Dict[str, Any]] = None
    contexto: Optional[Dict[str, Any]] = Field(default_factory=lambda: {"timestamp": datetime.now().isoformat()})


class EstadoTarea(str, Enum):
    PENDIENTE = "pending"
    INTERPRETADO = "interpreted"
    EN_PROGRESO = "in_progress"
    COMPLETADA = "completed"
    FALLIDA = "failed"
    CANCELADA = "cancelled"
    CHAT = "chat"


TRANSICIONES = {
    EstadoTarea.PENDIENTE: "procesar_nueva_tarea",
    EstadoTarea.INTERPRETADO: "continuar_tarea",
    EstadoTarea.EN_PROGRESO: "continuar_tarea",
    EstadoTarea.COMPLETADA: "procesar_resultado",
    EstadoTarea.FALLIDA: "procesar_fallo",
    EstadoTarea.CANCELADA: "procesar_cancelacion",
    EstadoTarea.CHAT: "procesar_chat",
}
