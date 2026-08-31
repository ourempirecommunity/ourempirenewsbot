from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from custom_annotations import ChatId

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.enums.button_style import ButtonStyle


def premium_chat_info(receiver_user_id: ChatId) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text='О Контенте',
                callback_data=f'content_{receiver_user_id}'
            ),
            InlineKeyboardButton(
                text='Правила',
                callback_data=f'rules_{receiver_user_id}'
            ),
            InlineKeyboardButton(
                text='Тег в хабе',
                callback_data=f'tag_{receiver_user_id}'
            ),
        ]
    ])


def wiki_register(user_id: ChatId) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text='Хочу!',
            callback_data=f'wiki_reg_{user_id}',
            style=ButtonStyle.SUCCESS
        ),
        InlineKeyboardButton(
            text='Отмена',
            callback_data=f'cancel',
            style=ButtonStyle.DANGER
        )
    ]])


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

def appeal_new(user_id: ChatId) -> InlineKeyboardMarkup:
    """admin"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text='Принять',
                callback_data=f'appeal_new_take_{user_id}',
                style=ButtonStyle.SUCCESS
            )
        ],
        [
            InlineKeyboardButton(
                text='Отклонить',
                callback_data=f'appeal_new_deny_{user_id}',
                style=ButtonStyle.DANGER
            ),
            InlineKeyboardButton(
                text='Отстранить',
                callback_data=f'appeal_new_timeout_{user_id}',
                style=ButtonStyle.DANGER
            )
        ],
        [
            InlineKeyboardButton(
                text='◀️',
                callback_data=f'appeal_pg_prev_{user_id}'
            ),
            InlineKeyboardButton(
                text='▶️',
                callback_data=f'appeal_pg_next_{user_id}'
            )
        ]
    ])

def appeal_admin(user_id: ChatId) -> InlineKeyboardMarkup:
    """admin"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text='Прощение',
                callback_data=f'appeal_adm_forgive_{user_id}',
                style=ButtonStyle.SUCCESS
            ),
            InlineKeyboardButton(
                text='Отказ',
                callback_data=f'appeal_adm_reject_{user_id}',
                style=ButtonStyle.DANGER
            )
        ],
        [
            InlineKeyboardButton(
                text='◀️',
                callback_data=f'appeal_pg_prev_{user_id}'
            ),
            InlineKeyboardButton(
                text='▶️',
                callback_data=f'appeal_pg_next_{user_id}'
            )
        ]
    ])

def appeal_reaction(user_id: ChatId) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text='👍',
            callback_data=f'appeal_react_like_{user_id}'
        ),
        InlineKeyboardButton(
            text='👎',
            callback_data=f'appeal_react_dis_{user_id}'
        )
    ]])