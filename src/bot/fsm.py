from __future__ import annotations

from aiogram.fsm.state import StatesGroup, State


class Appeal(StatesGroup):
    user_message: State = State()
    """Ловить все сообщения апеллянта"""
    admin_message: State = State()
    """Ловить все сообщения разбирающего модератора"""
    admin_set_timeout: State = State()
    """Модератор выдаёт таймаут"""

class Wiki(StatesGroup):
    create_name: State = State()
    """Содание новой стати"""
    create_category: State = State()
    """Создание новой категории"""
    mail_input: State = State()
    """Ввод эл. почты"""
    mail_confirmation_code: State = State()
    """Ввод кода подтверждения, отправленного на эл. почту (:data:`.fsm.Wiki.input_email`)"""
