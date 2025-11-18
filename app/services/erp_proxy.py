from typing import Any, Dict, List, Optional

import httpx

from app.core.env import require_env


def _float_env(var_name: str) -> Optional[float]:
    try:
        return float(require_env(var_name))
    except ValueError:
        raise RuntimeError(f"Invalid float value for {var_name}")


ERP_TIMEOUT_CONNECT = _float_env("ERP_TIMEOUT_CONNECT")
ERP_TIMEOUT_READ = _float_env("ERP_TIMEOUT_READ")
ERP_TIMEOUT_WRITE = _float_env("ERP_TIMEOUT_WRITE")
ERP_TIMEOUT_POOL = _float_env("ERP_TIMEOUT_POOL")


class ERPProxy:
    def __init__(self, base_url: str, api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["DOLAPIKEY"] = api_key

        timeout = httpx.Timeout(
            connect=ERP_TIMEOUT_CONNECT,
            read=ERP_TIMEOUT_READ,
            write=ERP_TIMEOUT_WRITE,
            pool=ERP_TIMEOUT_POOL,
        )
        self.client = httpx.AsyncClient(base_url=self.base_url, timeout=timeout, headers=headers)

    async def close(self) -> None:
        await self.client.aclose()

    async def productos(self) -> List[Dict[str, Any]]:
        r = await self.client.get("/products")
        r.raise_for_status()
        return r.json()

    async def proposal_create_document(self, name: str) -> Dict[str, Any]:
        r = await self.client.post(f"/proposal/{name}/create/document")
        r.raise_for_status()
        return r.json()
