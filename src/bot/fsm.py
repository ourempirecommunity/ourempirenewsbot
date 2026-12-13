from __future__ import annotations

from aiogram.fsm.state import StatesGroup, State


class Appeal(StatesGroup):
    user_message: State = State()
    """Ловить все сообщения апеллянта"""
    admin_message: State = State()
    """Ловить все сообщения разбирающего модератора"""
    admin_set_timeout: State = State()
    """Модератор выдаёт таймаут"""