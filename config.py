import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
DB_PATH = BASE_DIR / "bot.sqlite3"
DATA_PATH = BASE_DIR / "data" / "transport.json"
I18N_DIR = BASE_DIR / "i18n"

if not BOT_TOKEN:
    raise RuntimeError(
        "BOT_TOKEN is not set. Copy .env.example to .env and paste the token "
        "you got from @BotFather."
    )
