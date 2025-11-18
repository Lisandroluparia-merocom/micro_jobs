from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import requests

from app.core.env import require_env


def _float_env(name: str) -> Optional[float]:
    try:
        return float(require_env(name))
    except ValueError:
        raise RuntimeError(f"Invalid float value for {name}")


PROPOSAL_HEALTH_TIMEOUT = _float_env("PROPOSAL_HEALTH_TIMEOUT")
PROPOSAL_REQUEST_TIMEOUT = _float_env("PROPOSAL_REQUEST_TIMEOUT")
URL_DOLIBARR = require_env("URL_DOLIBARR")
API_KEY_DOLIBARR = require_env("API_KEY_DOLIBARR")


class ProposalMicroserviceClient:
    def __init__(self):
        self.base_url = URL_DOLIBARR.rstrip("/")

    def test_connection(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/healthz", timeout=PROPOSAL_HEALTH_TIMEOUT)
            return response.status_code == 200
        except Exception:
            return False

    def crear_proposal_desde_historia(self, historia_data: Dict[str, Any]) -> Dict[str, Any]:
        if not historia_data.get("productos"):
            return {"success": False, "error": "No hay productos en la selección del veredicto"}

        socid = self._obtener_socid(historia_data.get("empresa")) or 1
        payload = self._construir_payload_microservicio(socid=socid, seleccion=historia_data)
        return self._enviar_al_microservicio(payload)

    def _obtener_socid(self, empresa_data: Any) -> Optional[int]:
        if empresa_data is None:
            return None
        if isinstance(empresa_data, (int, float)):
            return int(empresa_data)
        if isinstance(empresa_data, dict):
            for campo in ("ref", "id", "_id", "socid"):
                if campo in empresa_data:
                    try:
                        return int(empresa_data[campo])
                    except (TypeError, ValueError):
                        continue
        return None

    def _construir_payload_microservicio(self, socid: int, seleccion: Dict[str, Any]) -> Dict[str, Any]:
        metadata = seleccion.get("metadata", {})
        veredicto = metadata.get("veredicto", {})
        comentarios = veredicto.get("comentarios_critico", "")
        historia_id = seleccion.get("_key") or seleccion.get("id")

        lines = []
        for producto in seleccion.get("productos", []):
            line = self._crear_linea_microservicio(producto)
            if line:
                lines.append(line)

        if not lines:
            lines = [
                {
                    "desc": "Servicio según especificaciones",
                    "qty": 1,
                    "subprice": 100.0,
                    "tva_tx": 21.0,
                    "product_type": 1,
                }
            ]

        fecha_hoy = datetime.now().strftime("%Y-%m-%d")
        fecha_validez = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

        return {
            "socid": socid,
            "ref_client": f"ANAL_{historia_id}" if historia_id else "ANAL_001",
            "date": fecha_hoy,
            "date_valid": fecha_validez,
            "note_public": comentarios[:500] if comentarios else "",
            "note_private": f"Analisis ID: {historia_id}" if historia_id else "",
            "lines": lines,
        }

    def _crear_linea_microservicio(self, producto: Any) -> Optional[Dict[str, Any]]:
        if not isinstance(producto, dict):
            return None

        descripcion = producto.get("descripcion") or producto.get("label") or producto.get("text")
        if not descripcion:
            return None

        codigo = producto.get("codigo") or producto.get("ref") or producto.get("reference")
        cantidad = producto.get("cantidad", 1)
        try:
            cantidad = max(float(str(cantidad).replace(",", ".")), 1)
        except (TypeError, ValueError):
            cantidad = 1

        precio = self._obtener_precio_producto(producto)
        line = {
            "desc": str(descripcion).strip(),
            "qty": cantidad,
            "subprice": precio,
            "tva_tx": 21.0,
            "remise_percent": 0.0,
            "product_type": 0,
        }
        if codigo:
            line["ref"] = str(codigo).strip()
        product_id = producto.get("product_id") or producto.get("fk_product")
        if product_id:
            try:
                line["product_id"] = int(product_id)
            except (TypeError, ValueError):
                pass
        return line

    def _obtener_precio_producto(self, producto: Dict[str, Any]) -> float:
        multiprices = producto.get("multiprices", {})
        for key in ("1", "2", "3", "4", "5", "6", "7", "8"):
            precio = multiprices.get(key)
            if precio:
                try:
                    precio_temp = float(str(precio).replace(",", "."))
                    if precio_temp > 0:
                        return precio_temp
                except (ValueError, TypeError):
                    continue

        for campo in ("precio_unitario", "subprice", "price"):
            precio = producto.get(campo)
            if precio:
                try:
                    precio_temp = float(str(precio).replace(",", "."))
                    if precio_temp > 0:
                        return precio_temp
                except (ValueError, TypeError):
                    continue

        return 100.0

    def _enviar_al_microservicio(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        response = requests.post(
            f"{self.base_url}/api/index.php/proposals",
            json=payload,
            headers={"DOLAPIKEY": API_KEY_DOLIBARR, "Content-Type": "application/json"},
            timeout=PROPOSAL_REQUEST_TIMEOUT,
        )

        if response.status_code in (200, 201):
            return {
                "success": True,
                "proposal_id": response.text,
                "message": f"Proposal creado con éxito. ID: {response.text}",
                "url": f"{URL_DOLIBARR}/comm/propal/card.php?id={response.text}",
            }

        try:
            error_data = response.json()
        except ValueError:
            error_data = {"raw": response.text}

        return {
            "success": False,
            "error": f"Error HTTP {response.status_code}",
            "error_detail": error_data,
            "message": "Error al crear proposal via microservicio",
        }
