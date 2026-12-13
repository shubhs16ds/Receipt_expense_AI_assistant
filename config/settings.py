import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")
APP_TITLE = os.getenv("APP_TITLE", "Smart Receipt & Expense Triage Assistant").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_TEXT_MODEL = os.getenv("GROQ_TEXT_MODEL", "qwen/qwen3.8-27b").strip()
GROQ_VISION_MODEL = os.getenv("GROQ_VISION_MODEL", "").strip()

MAX_IMAGE_MB = int(os.getenv("MAX_IMAGE_MB", "8"))
DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "INR").strip().upper()
SUPPORTED_IMAGE_TYPES = (".png", ".jpg", ".jpeg", ".webp")
STORAGE_DIR = PROJECT_ROOT / "storage"


LOG_DIR = PROJECT_ROOT / "logs"
APP_LOG_PATH = LOG_DIR / "app.log"
EXPENSES_JSON_PATH = STORAGE_DIR / "expenses.json"
USAGE_JSON_PATH = STORAGE_DIR / "api_usage.json"
STORAGE_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)
