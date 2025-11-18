import json
import re
from typing import Any, Dict, List, Optional


class HistoriaManager:
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.veredicto = data.get("veredicto", {})
        self.interpretacion = self.veredicto.get("interpretacion", {})

    def _extraer_json_desde_markdown(self, texto: str) -> Dict[str, Any]:
        """Extrae JSON del formato markdown con ```json."""
        try:
            match = re.search(r"```json\s*(.*?)\s*```", texto, re.DOTALL)
            if match:
                json_str = match.group(1)
                return json.loads(json_str)
            return json.loads(texto)
        except (json.JSONDecodeError, AttributeError):
            return {}

    def _obtener_seleccion_ia(self, tipo: str, index: int = 0) -> Optional[Dict[str, Any]]:
        """Obtiene la selección IA para empresa o producto."""
        if tipo == "empresa":
            empresa_data = self.interpretacion.get("empresa", {})
            return empresa_data.get("seleccion_ia")
        if tipo == "producto":
            productos = self.interpretacion.get("productos", [])
            if index < len(productos):
                return productos[index].get("seleccion_ia")
        return None

    def _obtener_seleccion_humano(self, tipo: str, index: int = 0) -> Optional[Dict[str, Any]]:
        """Obtiene la selección humana para empresa o producto."""
        if tipo == "empresa":
            empresa_data = self.interpretacion.get("empresa", {})
            return empresa_data.get("seleccion_humano")
        if tipo == "producto":
            productos = self.interpretacion.get("productos", [])
            if index < len(productos):
                return productos[index].get("seleccion_humano")
        return None

    def crear_json_ia(self) -> Dict[str, Any]:
        """Crea JSON con productos y empresas generados por IA."""
        resultado = {"empresa": None, "productos": []}

        empresa_ia = self._obtener_seleccion_ia("empresa")
        if empresa_ia:
            resultado["empresa"] = empresa_ia

        productos_ia = []
        for i in range(len(self.interpretacion.get("productos", []))):
            producto_ia = self._obtener_seleccion_ia("producto", i)
            if producto_ia:
                productos_ia.append(producto_ia)

        resultado["productos"] = productos_ia
        return resultado

    def crear_json_humano(self) -> Dict[str, Any]:
        """Crea JSON con productos y empresas generados por humano, usando IA si no hay humano."""
        resultado = {"empresa": None, "productos": []}

        empresa_humano = self._obtener_seleccion_humano("empresa")
        empresa_ia = self._obtener_seleccion_ia("empresa")
        resultado["empresa"] = empresa_humano if empresa_humano is not None else empresa_ia

        productos = []
        for i in range(len(self.interpretacion.get("productos", []))):
            producto_humano = self._obtener_seleccion_humano("producto", i)
            producto_ia = self._obtener_seleccion_ia("producto", i)

            producto_final = producto_humano if producto_humano is not None else producto_ia
            if producto_final:
                cantidad = producto_ia.get("cantidad") if producto_ia else None
                if cantidad is not None:
                    producto_final["cantidad"] = cantidad
                productos.append(producto_final)

        resultado["productos"] = productos
        return resultado

    def obtener_analistas_json(self) -> Dict[str, List[Dict[str, Any]]]:
        """Extrae todos los JSON de los analistas."""
        analistas_json = {}

        for analista, mensajes in self.data.items():
            if analista == "veredicto":
                continue
            json_mensajes = []
            for mensaje in mensajes:
                json_data = self._extraer_json_desde_markdown(mensaje)
                if json_data:
                    json_mensajes.append(json_data)
            analistas_json[analista] = json_mensajes

        return analistas_json


def procesar_estructura_completa(data: Dict[str, Any]) -> Dict[str, Any]:
    """Procesa toda la estructura y devuelve ambos JSONs."""
    manager = HistoriaManager(data)

    return {
        "seleccion_ia": manager.crear_json_ia(),
        "seleccion_humano": manager.crear_json_humano(),
        "analistas_json": manager.obtener_analistas_json(),
    }


def guardar_json(data: Dict[str, Any], archivo_path: str) -> None:
    """Guarda un JSON en un archivo."""
    with open(archivo_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
