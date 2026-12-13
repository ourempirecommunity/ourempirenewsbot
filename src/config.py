from __future__ import annotations
from typing import TYPE_CHECKING, TypeAlias, Literal
from os import getenv
from zoneinfo import ZoneInfo
from pathlib import Path

if TYPE_CHECKING:
    from typedefs import ChatId

from dotenv import load_dotenv; load_dotenv()
from aiohttp import ClientTimeout

from errors import ConfigError


_StrThatCannotBeEmpty: TypeAlias = str
"""Строки, у которых в :func:`os.getenv` не предусмотрено значение по умолчанию, но они и не могут быть `None` или пустыми"""
# Для переменных, которые конвертируются в int() (аннотация int и ChatId), в случае невозможности конвертации, ошибку выплюнет сам python


AIOGRAM_TOKEN: _StrThatCannotBeEmpty = getenv('AIOGRAM_TOKEN', '')

LIBAPITELETHON_PROTOCOL: Literal['http', 'https'] = getenv('LIBAPITELETHON_PROTOCOL', 'http') # type: ignore[reportAssignmentType] # Проверка на соответствие проиходит ниже
LIBAPITELETHON_URL: str = getenv('LIBAPITELETHON_URL', '127.0.0.1:8000')

LIBAPIDOKUWIKI_URL: _StrThatCannotBeEmpty = getenv('LIBAPIDOKUWIKI_URL', '')
LIBAPIDOKUWIKI_TOKEN: str | None = getenv('LIBAPIDOKUWIKI_TOKEN')

DEFAULT_TIMEOUT: ClientTimeout = ClientTimeout(total=float(getenv('DEFAULT_TIMEOUT', 10.0)))
DEFAULT_PROXY_URL: str | None = getenv('DEFAULT_PROXY_URL')
DEFAULT_TIMEZONE: ZoneInfo = ZoneInfo(key=getenv('DEFAULT_TIMEZONE', 'Europe/Moscow'))

DATABASE_PATH_SCHEMA: Path = Path(getenv('DATABASE_PATH_SCHEMA', 'schema.sql'))
DATABASE_PATH_FILE: Path = Path(getenv('DATABASE_PATH_FILE', 'db.db'))
DATABASE_RESTRICTIONS_ID_NBYTES: int = int(getenv('DATABASE_RESTRICTIONS_ID_NBYTES', 4))
DATABASE_APPEALS_ID_NBYTES: int = int(getenv('DATABASE_APPEALS_ID_NBYTES', 2))

CHAT_ID_HUB: ChatId = int(getenv('CHAT_ID_HUB', ''))
CHAT_USERNAME_HUB: _StrThatCannotBeEmpty = getenv('CHAT_USERNAME_HUB', '')
CHAT_ID_ADMIN: ChatId = int(getenv('CHAT_ID_ADMIN', ''))
CHAT_ID_ADMIN_APPEAL_THREAD: int | None = int(getenv('CHAT_ID_ADMIN_APPEAL_THREAD', ''))
CHAT_ID_BOOSTY: ChatId = int(getenv('CHAT_ID_BOOSTY', ''))

CACHE_MAXIMUM_SIZE: int = int(getenv('CACHE_MAXIMUM_SIZE', 5))


for k, v in dict(locals()).items():
    if isinstance(v, _StrThatCannotBeEmpty) and not k.startswith('_') and not v:
        raise ConfigError(f'Переменная строка, которая не должна быть пустой - пустая (\'{k}\')')

if LIBAPITELETHON_PROTOCOL not in ('http', 'https'):
    raise ConfigError('Переменная LIBAPITELETHON_PROTOCOL может равняться только \'http\' or \'https\'')