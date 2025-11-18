import requests
from typing import Dict, Optional

from app.core.env import require_env


PROCCESSCONTROLER_URL = require_env("PROCCESSCONTROLER_URL")


class ProccessControlerProxy:
    """Cliente para el micro de similitud de datos en Milvus."""

    def __init__(self, base_url: str = PROCCESSCONTROLER_URL, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.headers = {"Content-Type": "application/json"}
        if api_key:
            self.headers["X-API-Key"] = api_key

    def similarity_product(self, query, codigo: str = "", numero_resultados: int = 15, min_score: float = 0.0) -> Dict:
        response = requests.get(
            f"{self.base_url}/product/similarity",
            params={
                "codigo": codigo,
                "query": query,
                "numero_resultados": numero_resultados,
                "min_score": min_score,
            },
            headers=self.headers,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def similarity_client(self, query: str, numero_resultados: int = 15, min_score: float = 0.0) -> Dict:
        response = requests.get(
            f"{self.base_url}/client/similarity",
            params={
                "query": query,
                "numero_resultados": numero_resultados,
                "min_score": min_score,
            },
            headers=self.headers,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
