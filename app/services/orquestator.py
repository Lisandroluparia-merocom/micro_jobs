import requests

from app.core.env import require_env


BASE_URL_ORQUESTATOR = require_env("BASE_URL_ORQUESTATOR")


def create_card(board_id: str, title: str, description: str = "", list_name: str | None = None, swimlane_name: str | None = None) -> dict:
    url = f"{BASE_URL_ORQUESTATOR}/card/create"
    payload = {
        "board_id": board_id,
        "title": title,
        "description": description,
        "list_name": list_name,
        "swimlane_name": swimlane_name,
    }
    resp = requests.post(url, json=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()
