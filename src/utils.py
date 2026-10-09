from __future__ import annotations
from typing import TYPE_CHECKING, Literal
from re import sub as re_sub
from datetime import datetime
from zoneinfo import ZoneInfo
from babel.dates import format_datetime, format_timedelta
from email.message import EmailMessage
from secrets import token_urlsafe as secrets_token_urlsafe

if TYPE_CHECKING:
    from datetime import timedelta
    from aiogram.types import CallbackQuery, ChatIdUnion
    from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter
    from .typedefs import ChatId, StringError
    from .dtos import Appeal

from aiosmtplib import send as aiosmtp_send
from aiogram.types import User

from .config import (
    DEFAULT_TZ,
    HUB_CHAT_USERNAME,
    SMTP_HOSTNAME, SMTP_PORT, SMTP_USE_TLS, SMTP_USERNAME, SMTP_PASSWORD,
    appeals_active
)
from .singleton import get_lt
from . import log


def datetime_now(tz: ZoneInfo | str = DEFAULT_TZ) -> datetime:
    """
    :param tz: Информация о часовом поясе. Если :code:`None`, то будет использовать :data:`config.DEFAULT_TZ`.
    :return datetime: :meth:`datetime.datetime.now` с подставленным *tz*.
    """
    return datetime.now(ZoneInfo(tz) if isinstance(tz, str) else tz)

def token_urlsafe(nbytes: int | None = None) -> str:
    return secrets_token_urlsafe(nbytes)


def nohtml(string: str) -> str:
    """
    Source: https://www.geeksforgeeks.org/python/how-to-remove-html-tags-from-string-in-python/

    :return str: *string* with no HTML tags.
    """
    return re_sub(r'<.*?>', '', string)


def parse_date( # TODO Рефакторинг функции
    dt: float | datetime | None,
    format: Literal[
        'H:mm',
        'H:mm, d MMMM'
    ] = 'H:mm, d MMMM',
    tzinfo: ZoneInfo | str | None = DEFAULT_TZ,
    locale: str = 'ru',
    as_timedeta: bool = False
) -> str:
    """
    Прослойка между функцией :func:`babel.dates.format_datetime`/:func:`babel.dates.format_timedelta`.

    :return str: Отформатированная строка. Но если *dt* :code:`None`, то вернётся "навсегда".
    """
    if dt is None:
        return 'навсегда'
    elif isinstance(dt, float):
        dt = datetime.fromtimestamp(dt)

    if as_timedeta:
        now = datetime_now(dt.tzinfo)
        if dt > now:
            td: timedelta = dt - now
        else:
            td: timedelta = now - dt
    elif tzinfo and isinstance(tzinfo, str):
        tzinfo = ZoneInfo(tzinfo)

    if as_timedeta:
        return format_timedelta(td, locale=locale)
    return format_datetime(dt, format, tzinfo, locale)

def parse_time(
    time: tuple[str | int, str],
    timestamp: datetime | float | None = None
) -> datetime | StringError:
    """
    :param time: Парсится на соответствие с видом, например, "30 минут". После, преобразуется во :code:`float`.
    :param timestamp: К какому времени прибавить *time*. Если :code:`None`, то будет создан :code:`timestamp` :meth:`datetime.datetime.now`.
    :return Успех: Полученный :class:`datetime.datetime`, :code:`None`.
    :return Ошибка: :code:`None`, :func:`utils.http_error`.
    """
    decimal: int = 0
    string: str = time[1].strip().removesuffix('.')
    multiply: int = 0

    if not isinstance(time[0], int):
        if not time[0].isdigit():
            return 'Первый аргумент должен быть числом'
        decimal = int(time[0])
    else:
        decimal = time[0]

    if timestamp is None:
        timestamp = datetime_now().timestamp()
    elif isinstance(timestamp, datetime):
        timestamp = timestamp.timestamp()

    match string:
        case "c" | "сек" | "секунда" | "секунд" | "секунды" | "секунду":
            pass
        case "м" | "мин" | "минута" | "минут" | "минуты":
            multiply = 60
        case "ч" | "час" | "часов" | "часа":
            multiply = 3_600
        case "д" | "дн" | "день" | "день" | "дня" | "дней":
            multiply = 86_400
        case "н" | "нед" | "недель" | "неделя" | "неделей" | "недели":
            multiply = 604_800
        case "мес" | "месяц" | "месяцев" | "месяца":
            multiply = 2_592_000
        case _:
            return 'Неизвестный тип времени'

    result_date: float = timestamp + float(decimal * multiply)

    if result_date >= timestamp + (31_536_000.0 + 86_400.1):
        # Если итоговое время больше чем 366 дней, то уменьшает до 365 дней. Ограничение Телеграма
        result_date = timestamp + 31_536_000.0
    elif result_date < timestamp + 30.0:
        # Если итоговое время меньше 30 секунд, то устанавливаем 30 секунд. Ограничение Телеграма
        result_date = timestamp + 30.0

    return datetime.fromtimestamp(result_date, DEFAULT_TZ)


def get_callback_data(callback: CallbackQuery, maxsplit: int = -1) -> tuple[list[str], ChatId | None]:
    callback_data: list[str] = callback.data.split('_', maxsplit)
    chat_id: ChatId | None = None

    if callback_data[-1].isdigit():
        chat_id = int(callback_data[-1])

    return callback_data, chat_id


def get_appeal(
    user_id: ChatId,
    check_admin: bool = False,
    from_user_id: ChatId | None = None
) -> Appeal | StringError:
    appeal = appeals_active.get(user_id, None)

    if appeal is None:
        return 'Эта апелляция не существует'
    elif check_admin and appeal.admin:
        if from_user_id:
            if from_user_id != appeal.admin.id:
                return 'Это не твоя апелляция'
        else:
            return f'Эту апелляцияю уже разбирает {appeal.admin.full_name}'

    return appeal


def output_exception(exception: Exception) -> str:
    if isinstance(exception, TelegramBadRequest):
        return f'🤔 <b>Ошибка Телеграма.</b> Может ты не состоишь в <a href="https://t.me/{HUB_CHAT_USERNAME}">Хабе</a>?'
    if isinstance(exception, TelegramRetryAfter):
        exception_rows: list[str] = str(exception).split('\n')
        exception_row1: list[str] = exception_rows[0].split(' ')
        exception_row1_length: int = len(exception_row1) - 1
        return f'{exception_row1[exception_row1_length - 1]} {exception_row1[-1][:-1]}'


def translate(string: str) -> str:
    return get_lt().translate(string, 'ru', 'en')

async def send_mail(
    to: str,
    mail_type: Literal['confirmation_code'],
    **kwargs
):
    message: EmailMessage = EmailMessage()

    message['From'] = SMTP_USERNAME
    message['To'] = to

    if mail_type == 'confirmation_code':
        confirmation_code: str = kwargs['confirmation_code']
        message['Subject'] = 'Код потверждения'
        message.set_content(
            f'<h3>Привет!</h3>'
             'На эту почту поступал запрос на получения кода подтверждения.<br>'
            f'<h4><u>Вот он: <code>{confirmation_code}</code></u></h4>'
             '<b>Никому не сообщай этот код!</b> Если у тебя попросили назвать его, то это мошенники.<br>'
             'Если же ты вовсе не отправлял никаких запросов, или понятия не имеешь о чём вообще идёт речь, '
             'то <b>просто проигнорируй это письмо</b>. '
             '<h4>Хорошего настроения!</h4>'
             '<i>Это письмо одностороннее. Отвечать на него нет смысла.</i>',
             subtype='html'
        )

    try:
        response = await aiosmtp_send(
            message,
            hostname=SMTP_HOSTNAME,
            port=SMTP_PORT,
            use_tls=SMTP_USE_TLS,
            username=SMTP_USERNAME,
            password=SMTP_PASSWORD
        )
    except Exception as e:
        log.record(f'utils.py: send_mail(): error = {e}, locals() = {locals()}')
        return None
    else:
        return response


def user_doe(user_id: ChatIdUnion) -> None:
    return User(
        id=user_id if isinstance(user_id, int) else 0,
        is_bot=False,
        first_name=user_id,
        username=user_id if isinstance(user_id, str) else None
    )
