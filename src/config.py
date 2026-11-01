from __future__ import annotations
from os import getenv
from zoneinfo import ZoneInfo

from dotenv import load_dotenv; load_dotenv()


BOT_TOKEN: str = getenv('BOT_TOKEN')
PROXY_URL: str = getenv('PROXY_URL')

DEFAULT_TIMEZONE: ZoneInfo = ZoneInfo(getenv('DEFAULT_TIMEZONE', 'Europe/Moscow'))
RESTRICTIONS_ID_NBYTES: int = int(getenv('RESTRICTIONS_ID_NBYTES', '4'))

CHAT_ID_HUB: int = int('-100' + getenv('CHAT_ID_HUB').removeprefix('-100'))
CHAT_USERNAME_HUB: str = getenv('CHAT_USERNAME_HUB')
CHAT_ID_ADMIN: int = int('-100' + getenv('CHAT_ID_ADMIN').removeprefix('-100'))
CHAT_ID_BOOSTY: int = int('-100' + getenv('CHAT_ID_BOOSTY').removeprefix('-100'))