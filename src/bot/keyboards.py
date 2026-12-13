from __future__ import annotations
from typing import TYPE_CHECKING, overload, Literal

if TYPE_CHECKING:
    from typedefs import UserId

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.enums.button_style import ButtonStyle


appeal_send: InlineKeyboardMarkup = InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(
        text='Обжаловать',
        callback_data='appeal_send',
        style=ButtonStyle.DANGER
    ),
    InlineKeyboardButton(
        text='Отмена',
        callback_data='cancel'
    )
]])

@overload
def appeal_pages_navigation(user_id: UserId, *, as_keyboard: Literal[True] = True) -> InlineKeyboardMarkup: ...

@overload
def appeal_pages_navigation(user_id: UserId, *, as_keyboard: Literal[False]) -> list[InlineKeyboardButton]: ...

def appeal_pages_navigation(user_id: UserId, *, as_keyboard: bool = True) -> InlineKeyboardMarkup | list[InlineKeyboardButton]:
    buttons: list[InlineKeyboardButton] = [
        InlineKeyboardButton(
            text='◀️',
            callback_data=f'appeal_page_prev_{user_id}'
        ),
        InlineKeyboardButton(
            text='▶️',
            callback_data=f'appeal_page_next_{user_id}'
        )
    ]

    if as_keyboard:
        return InlineKeyboardMarkup(inline_keyboard=[buttons])
    return buttons

def appeal_sended(user_id: UserId, *, include_pages_navigation: bool = True) -> InlineKeyboardMarkup:
    inline_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text='Разобрать',
                callback_data=f'appeal_take_{user_id}',
                style=ButtonStyle.SUCCESS
            )
        ],
        [
            InlineKeyboardButton(
                text='Отказ без разбора',
                callback_data=f'appeal_deny_{user_id}',
                style=ButtonStyle.DANGER
            ),
            InlineKeyboardButton(
                text='Таймаут',
                callback_data=f'appeal_timeout_{user_id}',
                style=ButtonStyle.PRIMARY
            )
        ]
    ])

    if include_pages_navigation:
        inline_keyboard.inline_keyboard.append(appeal_pages_navigation(user_id, as_keyboard=False))

    return inline_keyboard

def appeal_taken(user_id: UserId, *, include_pages_navigation: bool = True) -> InlineKeyboardMarkup:
    inline_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text='Прощение',
            callback_data=f'appeal_forgive_{user_id}',
            style=ButtonStyle.SUCCESS
        ),
        InlineKeyboardButton(
            text='Отказ',
            callback_data=f'appeal_reject_{user_id}',
            style=ButtonStyle.DANGER
        )
    ]])

    if include_pages_navigation:
        inline_keyboard.inline_keyboard.append(appeal_pages_navigation(user_id, as_keyboard=False))

    return inline_keyboard

def appeal_react(user_id: UserId, *, include_pages_navigation: bool = True) -> InlineKeyboardMarkup:
    # То, на какое сообщение ставится реакция,
    # должно определяться в сервисе, по current
    inline_keyboard = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text='👍',
            callback_data=f'appeal_react_like_{user_id}'
        ),
        InlineKeyboardButton(
            text='👎',
            callback_data=f'appeal_react_dis_{user_id}'
        ),
        InlineKeyboardButton(
            text='❤️',
            callback_data=f'appeal_react_heart_{user_id}'
        )
    ]])

    if include_pages_navigation:
        inline_keyboard.inline_keyboard.append(appeal_pages_navigation(user_id, as_keyboard=False))

    return inline_keyboard