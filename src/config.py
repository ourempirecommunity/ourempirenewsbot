from __future__ import annotations


#   .env    #

from dotenv import load_dotenv; load_dotenv()
from os import getenv

_PROXY_URL: str | None = getenv('PROXY_URL', None)

_BOT_TOKEN: str = getenv('BOT_TOKEN')

DOKUWIKI_URL: str = getenv('DOKUWIKI_URL')
_DOKUWIKI_TOKEN: str = getenv('DOKUWIKI_TOKEN')

#   aiogram     #

from aiogram import Bot
if _PROXY_URL:
    from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.default import DefaultBotProperties

from aiogram.enums import ParseMode

if _PROXY_URL:
    _session: AiohttpSession | None = AiohttpSession(
        proxy=_PROXY_URL
    )
else:
    _session: AiohttpSession | None = None
_default: DefaultBotProperties = DefaultBotProperties(
    parse_mode=ParseMode.HTML,
    link_preview_is_disabled=True
)
bot: Bot = Bot(
    token=_BOT_TOKEN,
    session=_session,
    default=_default
)

#   ourempirenewsbot    #

from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

if TYPE_CHECKING:
    from custom_annotations import ChatId, ChatUsername
    from custom_types import Appeal

HUB_CHAT_ID: ChatId = -1002224341417
"""TID Главного чата для бота"""
HUB_CHAT_USERNAME: ChatUsername | None = 'oerChat'
PREMIUM_CHAT_ID: ChatId = -1002152817927
"""TID Премиум чата"""

ADMIN_CHAT_ID: ChatId = -1002062958469
"""TID Чата администрации"""
ADMIN_CHAT_APPEALS_THREAD_ID: int | None = 65368
"""TID Топика, в который будут посылаться апелляции. :code:`None` чтобы без топиков"""

LOG_FILE_PATH: str = 'logs.txt'
"""Путь, куда сохранять логи"""

DEFAULT_TZ: ZoneInfo = ZoneInfo('Europe/Moscow')
"""Глобальный часовой пояс"""

appeals_active: dict[ChatId, Appeal] = {}
"""Список открытых апелляций"""