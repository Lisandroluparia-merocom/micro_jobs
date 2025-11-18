from pathlib import Path

from dotenv import load_dotenv

# Carga automática de variables definidas en .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")
