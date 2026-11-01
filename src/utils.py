from __future__ import annotations
from datetime import datetime
from zoneinfo import ZoneInfo
from secrets import token_urlsafe as secrets_token_urlsafe

from config import DEFAULT_TIMEZONE


def datetime_now(tz: ZoneInfo | str = DEFAULT_TIMEZONE) -> datetime:
    """
    :param ZoneInfo | str = DEFAULT_TIMEZONE tz: Информация о часовом поясе. Если :code:`None`, то будет использовать :data:`config.DEFAULT_TZ`.
    :return datetime: :meth:`datetime.datetime.now` с подставленным *tz*.
    """
    return datetime.now(ZoneInfo(tz) if isinstance(tz, str) else tz)

def token_urlsafe(nbytes: int | None = None) -> str:
    """
    :param int | None = None nbytes: Количество битов. От этого зависит длинна сгенерированного ключа.
    :return str: Сгенерированный ключ.
    """
    return secrets_token_urlsafe(nbytes)