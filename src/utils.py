from __future__ import annotations
from typing import Literal, TYPE_CHECKING
from re import sub as re_sub
from datetime import datetime
from zoneinfo import ZoneInfo
from secrets import token_urlsafe as secrets_token_urlsafe

if TYPE_CHECKING:
    from datetime import timedelta

from babel.dates import format_datetime, format_timedelta

from config import DEFAULT_TIMEZONE


def datetime_now(tz: ZoneInfo | None = DEFAULT_TIMEZONE) -> datetime:
    """
    Прослойка для :meth:`datetime.datetime.fromtimestamp`.

    :param ZoneInfo | None = DEFAULT_TIMEZONE tz: Информация о часовом поясе.
    :return datetime: :meth:`datetime.datetime.now` с подставленным *tz*.
    """
    return datetime.now(tz or DEFAULT_TIMEZONE)

def fromtimestamp(timestamp: float, tz: ZoneInfo | None = DEFAULT_TIMEZONE) -> datetime:
    """
    Прослойка для :meth:`datetime.datetime.fromtimestamp`.

    :param float timestamp: UNIX Timestamp.
    :return ZoneInfo | None = DEFAULT_TIMEZONE tz: Информация о часовом поясе.
    """
    return datetime.fromtimestamp(timestamp, tz or DEFAULT_TIMEZONE)


def token_urlsafe(nbytes: int | None = None) -> str:
    """
    Прослойка для :func:`secrets.token_urlsafe`.

    :param int | None = None nbytes: Количество битов. От этого зависит длинна сгенерированного ключа.
    :return str: Сгенерированный ключ.
    """
    return secrets_token_urlsafe(nbytes)

def nohtml(string: str) -> str:
    """
    Source: https://www.geeksforgeeks.org/python/how-to-remove-html-tags-from-string-in-python/

    :return str: *string* with no HTML tags.
    """
    return re_sub(r'<.*?>', '', string)


def parse_date( # TODO Рефакторинг функции
    dt: datetime | None,
    format: str | Literal[
        'H:mm, d MMMM',
        'H:mm',
        'd MMMM'
    ] = 'H:mm, d MMMM',
    as_timedeta: bool = False
) -> str:
    """
    Прослойка между функцией :func:`babel.dates.format_datetime`/:func:`babel.dates.format_timedelta`.

    :return str: Отформатированная строка. Но если *dt* :code:`None`, то вернётся "навсегда".
    """
    if dt is None:
        return 'навсегда'

    if as_timedeta:
        now = datetime_now(dt.tzinfo) # type: ignore[reportArgumentType] # Параметр tzinfo это объект класса ZoneInfo
        if dt > now:
            td: timedelta = dt - now
        else:
            td: timedelta = now - dt

    if as_timedeta:
        # Переменная td создаётся если is_timdelta равна True.
        # Это условие срабатывает при тех же условиях.
        return format_timedelta(td, locale='ru') # type: ignore[reportPossiblyUnboundVariable]
    return format_datetime(dt, format, DEFAULT_TIMEZONE, 'ru')


async def none() -> None:
    return None