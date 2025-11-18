from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.proccess_controler import ProccessControlerProxy


router = APIRouter(prefix="/productos", tags=["Productos"])


class ProductosRequest(BaseModel):
    productos: List[str] = Field(..., description="Lista de productos a buscar similares.")


class ProductosResponse(BaseModel):
    respuesta: List[dict]
    mode: str


@router.post(
    "/similar",
    response_model=ProductosResponse,
    summary="Buscar productos similares",
    description="Encapsula la llamada a Process Controller para obtener productos parecidos a los solicitados.",
)
def find_similar_products(payload: ProductosRequest) -> ProductosResponse:
    if not payload.productos:
        raise HTTPException(status_code=400, detail="Debe proporcionar al menos un producto.")

    proxy = ProccessControlerProxy()
    try:
        similitudes = proxy.similarity_product(
            query=payload.productos,
            codigo="",
            numero_resultados=7,
            min_score=0.1,
        )["results"]
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    productos_filtrados = [{k: p[k] for k in ("ref", "label") if k in p} for p in similitudes]

    return ProductosResponse(respuesta=productos_filtrados, mode="online")
