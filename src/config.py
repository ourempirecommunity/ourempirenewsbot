from __future__ import annotations

#   .env    #

from dotenv import load_dotenv; load_dotenv()
from os import getenv

_PROXY_URL: str | None = getenv('PROXY_URL', None)

_BOT_TOKEN: str = getenv('BOT_TOKEN')

DOKUWIKI_URL: str = getenv('DOKUWIKI_URL')
DOKUWIKI_TOKEN: str = getenv('DOKUWIKI_TOKEN')

LIBRETRANSLATE_URL: str = getenv('LIBRETRANSLATE_URL')

SMTP_HOSTNAME: str = getenv('SMTP_HOSTNAME')
SMTP_PORT: int = int(getenv('SMTP_PORT'))
SMTP_USE_TLS: bool = bool(int(getenv('SMTP_USE_TLS')))
SMTP_USERNAME: str = getenv('SMTP_USERNAME')
SMTP_PASSWORD: str = getenv('SMTP_PASSWORD')

#   aiogram     #

from aiogram import Bot
if _PROXY_URL:
    from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.default import DefaultBotProperties

from aiogram.enums import ParseMode

_session: AiohttpSession | None = None
if _PROXY_URL:
    _session = AiohttpSession(
        proxy=_PROXY_URL
    )
_default: DefaultBotProperties = DefaultBotProperties(
    parse_mode=ParseMode.HTML,
    link_preview_is_disabled=True
)
bot: Bot = Bot(
    token=_BOT_TOKEN,
    session=_session,
    default=_default
)
"""Объект бота"""

#   ourempirenewsbot    #

from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

if TYPE_CHECKING:
    from .typedefs import ChatId, ChatUsername
    from .dtos import Appeal

from aiogram.types import ChatPermissions

from .typedefs import DokuWikiGroups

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

DOKUWIKI_GROUPS: dict[str, str] = {
    DokuWikiGroups.USER: 'создавать и править статьи и категории',
    DokuWikiGroups.MEDIA: 'добавлять картинки',
    DokuWikiGroups.UNIQUE: 'есть особые права для конкретной статьи или категории',
    DokuWikiGroups.ADMIN: 'полные права администратора'
}
"""Права групп на вики"""

appeals_active: dict[ChatId, Appeal] = {}
"""Список открытых апелляций"""

DEFAULT_CHAT_PERMISSIONS: ChatPermissions = ChatPermissions(
    can_send_messages=True,
    can_send_audios=True,
    can_send_documents=True,
    can_send_photos=True,
    can_send_videos=True,
    can_send_video_notes=True,
    can_send_voice_notes=True,
    can_send_polls=True,
    can_send_other_messages=True,
    can_add_web_page_previews=True,
    can_react_to_messages=True
)