from __future__ import annotations
from typing import TYPE_CHECKING
from re import sub as re_sub
from datetime import datetime
from zoneinfo import ZoneInfo
from babel.dates import format_datetime, format_timedelta

if TYPE_CHECKING:
    from datetime import timedelta
    from aiogram.types import CallbackQuery, Message
    from custom_annotations import ChatId, StringError
    from custom_types import Appeal, Restriction

from config import (
    DEFAULT_TZ,
    appeals_active
)
import database

def nohtml(string: str) -> str:
    """
    Source: https://www.geeksforgeeks.org/python/how-to-remove-html-tags-from-string-in-python/

    :return: *string* with no HTML tags.
    """
    return re_sub(r'<.*?>', '', string)


def parse_date( # TODO Рефакторинг функции
    your_datetime: float | datetime | None,
    format: str = 'H:mm, d MMMM',
    tzinfo: ZoneInfo | str = DEFAULT_TZ,
    locale: str = 'ru',
    as_timedeta: bool = False
) -> str:
    """
    В качестве часового пояса по умолчанию используется переменная :data:`config.tz` (а также если в качестве *tzinfo* был передан :code:`None`).

    :returns: Возвращает строку с отформатированным данным "дейттаймом" (*dt*). Но если *dt* является :code:`None`, то возвращается пустая строка.
    """
    if your_datetime is None:
        return 'навсегда'
    if isinstance(your_datetime, float):
        your_datetime = datetime.fromtimestamp(your_datetime)

    if as_timedeta:
        timedelta: timedelta = your_datetime - datetime.now(your_datetime.tzinfo)

    elif isinstance(tzinfo, str):
        tzinfo = ZoneInfo(tzinfo)

    if as_timedeta:
        return format_timedelta(timedelta, locale=locale)
    return format_datetime(your_datetime, format, tzinfo, locale)

def parse_time(time: tuple[str | int, str], timestamp: datetime | float | None = None) -> datetime | StringError:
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
        timestamp = datetime.now(DEFAULT_TZ).timestamp()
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


def get_callback_data(callback: CallbackQuery) -> tuple[list[str], ChatId | None]:
    callback_data: list[str] = callback.data.split('_')
    chat_id: ChatId | None = None

    if callback_data[-1].isdigit():
        chat_id = int(callback_data[-1])

    return callback_data, chat_id


def get_appeal(user_id: ChatId, check_admin: bool = False, from_user_id: ChatId | None = None) -> Appeal | StringError:
    appeal = appeals_active.get(user_id, None)

    if appeal is None:
        return 'Эта апелляция не существует'
    if check_admin and appeal.admin:
        if from_user_id:
            if from_user_id != appeal.admin.id:
                return 'Это не твоя апелляция'
        else:
            return f'Эту апелляцияю уже разбирает {appeal.admin.full_name}'


    return appeal

async def get_appeal_timeout(user_id: ChatId) -> Restriction | None:
    restriction = await database.db.restrictions_read(user_id)
    if restriction:
        return restriction


def get_retryafter_cooldown(exception: Exception) -> str:
    exception_rows: list[str] = str(exception).split('\n')
    exception_row1: list[str] = exception_rows[0].split(' ')
    exception_row1_length: int = len(exception_row1) - 1
    return f'{exception_row1[exception_row1_length - 1]} {exception_row1[-1][:-1]}'


def msglnk(message: Message) -> str:
    chat_id = int(str(message.chat.id).removeprefix('-100'))
    if message.is_topic_message:
        return f'https://t.me/c/{chat_id}/{message.message_thread_id}/{message.message_id}'
    return f'https://t.me/c/{chat_id}/{message.message_id}'
