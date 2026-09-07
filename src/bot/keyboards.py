from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..typedefs import ChatId
    from ..dtos import WikiUser

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.enums.button_style import ButtonStyle

from ..typedefs import CallbackData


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
            callback_data=CallbackData.CANCEL,
            style=ButtonStyle.DANGER
        )
    ]])

def wiki_options(wiki_user: WikiUser) -> InlineKeyboardMarkup:
    inline_keyboard: list[list[InlineKeyboardButton]] = []

    inline_keyboard.append([
        InlineKeyboardButton(
            text='📝 Создать новую статью или категорию',
            callback_data='wiki_create',
            style=ButtonStyle.SUCCESS
        )
    ])
    if wiki_user.mail:
        inline_keyboard.append([
            InlineKeyboardButton(
                text='✉️ Изменить почту',
                callback_data='wiki_mail'
            )
        ])
    else:
        inline_keyboard.append([
            InlineKeyboardButton(
                text='🖼️ Получить право добавлять картинки',
                callback_data='wiki_mail_new',
                style=ButtonStyle.PRIMARY
            )
        ])
    inline_keyboard.append([
        InlineKeyboardButton(
            text='🛡️ Стать модератором',
            callback_data='wiki_moder'
        )
    ])
    inline_keyboard.append([
        InlineKeyboardButton(
            text='🔏 Изменить пароль',
            callback_data='wiki_password'
        ),
        InlineKeyboardButton(
            text='🧹 Удалить аккаунт',
            callback_data='wiki_delete',
            style=ButtonStyle.DANGER
        )
    ])
    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)

def wiki_create(categories: list[str], current_category: str = 'root') -> InlineKeyboardMarkup:
    inline_keyboard: list[list[InlineKeyboardButton]] = [[]]
    inline_keyboard_row1: list[InlineKeyboardButton] = []

    inline_keyboard_row1.append(InlineKeyboardButton(
        text='Принять',
        callback_data=f'wiki_create_confirm',
        style=ButtonStyle.SUCCESS
    ))
    if current_category != 'root':
        prev_category: str = 'root'
        if ':' in current_category:
            current_category_list: list[str] = current_category.split(':')
            current_category_list.pop()
            prev_category = ':'.join(current_category_list)
        inline_keyboard_row1.append(InlineKeyboardButton(
            text='Назад',
            callback_data=f'wiki_create_{prev_category}',
            style=ButtonStyle.DANGER
        ))
    inline_keyboard_row1.append(InlineKeyboardButton(
        text='Создать новую',
        callback_data='wiki_create_new',
        style=ButtonStyle.PRIMARY
    ))
    inline_keyboard.append(inline_keyboard_row1)

    if categories:
        for category in categories:
            inline_keyboard.append([InlineKeyboardButton(
                text=category,
                callback_data=f'wiki_create_{category}'
            )])
    else:
        inline_keyboard.append([InlineKeyboardButton(
            text='Нет подкатегорий...',
            callback_data=CallbackData.DO_NOTHING
        )])

    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)

def wiki_create_category(new_category: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(
            text='Хорошо',
            callback_data=f'wiki_create_{new_category}',
            style=ButtonStyle.SUCCESS
        ),
        InlineKeyboardButton(
            text='Заново',
            callback_data='wiki_create_new',
            style=ButtonStyle.DANGER
        )
    ]])

wiki_mail: InlineKeyboardMarkup = InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(
        text='Продолжить',
        callback_data='wiki_mail',
        style=ButtonStyle.SUCCESS
    ),
    InlineKeyboardButton(
        text='Не хочу',
        callback_data=CallbackData.CANCEL,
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
        callback_data=CallbackData.CANCEL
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
