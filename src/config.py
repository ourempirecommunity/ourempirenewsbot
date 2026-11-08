from __future__ import annotations
from os import getenv
from zoneinfo import ZoneInfo
from pathlib import Path

from dotenv import load_dotenv; load_dotenv()


BOT_TOKEN: str = getenv('BOT_TOKEN')
PROXY_URL: str | None = getenv('PROXY_URL', None)

DEFAULT_TIMEZONE: ZoneInfo = ZoneInfo(getenv('DEFAULT_TIMEZONE', 'Europe/Moscow'))
RESTRICTIONS_ID_NBYTES: int = int(getenv('RESTRICTIONS_ID_NBYTES', '4'))

CHAT_ID_HUB: int = int('-100' + getenv('CHAT_ID_HUB').removeprefix('-100'))
CHAT_USERNAME_HUB: str = getenv('CHAT_USERNAME_HUB')
CHAT_ID_ADMIN: int = int('-100' + getenv('CHAT_ID_ADMIN').removeprefix('-100'))
CHAT_ID_BOOSTY: int = int('-100' + getenv('CHAT_ID_BOOSTY').removeprefix('-100'))

PATH_DATABASE_SCHEMA: Path = Path(getenv('PATH_DATABASE_SCHEMA', 'schema.sql'))
PATH_DATABASE_FILE: Path = Path(getenv('PATH_DATABASE_FILE', 'db.db'))

API_TELETHON_PROTOCOL: str = getenv('API_TELETHON_PROTOCOL', 'http')
API_TELETHON_URL: str = getenv('API_TELETHON_URL', '127.0.0.1:8000')