from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
from zoneinfo import ZoneInfo
from secrets import token_urlsafe as secrets_token_urlsafe

if TYPE_CHECKING:
    from typedefs import Timestamp

from config import DEFAULT_TIMEZONE


def zoneinfo(tz: str | None = None) -> ZoneInfo:
    """
    Преобразует *tz* в :class:`ZoneInfo`.
    Если *tz* равен :code:`None`, то возвращает :data:`config.DEFAULT_TIMEZONE`.
    """
    if tz:
        return ZoneInfo(tz)
    return DEFAULT_TIMEZONE

def datetime_now(tz: ZoneInfo = DEFAULT_TIMEZONE) -> datetime:
    """
    Прослойка для :meth:`datetime.datetime.fromtimestamp`.

    :param ZoneInfo = DEFAULT_TIMEZONE tz: Информация о часовом поясе.
    :return datetime: :meth:`datetime.datetime.now` с подставленным *tz*.
    """
    return datetime.now(tz)

def fromtimestamp(timestamp: Timestamp, tz: ZoneInfo = DEFAULT_TIMEZONE) -> datetime:
    """
    Прослойка для :meth:`datetime.datetime.fromtimestamp`.

    :param Timestamp timestamp: Таймштайп.
    :return ZoneInfo = DEFAULT_TIMEZONE tz: Информация о часовом поясе.
    """
    return datetime.fromtimestamp(timestamp, tz)


def token_urlsafe(nbytes: int | None = None) -> str:
    """
    Прослойка для :func:`secrets.token_urlsafe`.

    :param int | None = None nbytes: Количество битов. От этого зависит длинна сгенерированного ключа.
    :return str: Сгенерированный ключ.
    """
    return secrets_token_urlsafe(nbytes)