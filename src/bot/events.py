from __future__ import annotations
from typing import TYPE_CHECKING
from random import choice

if TYPE_CHECKING:
    from aiogram.types import ChatMemberUpdated, User

from aiogram import Router
from aiogram.filters import (
    ChatMemberUpdatedFilter,
    JOIN_TRANSITION, LEAVE_TRANSITION,
    KICKED,
    PROMOTED_TRANSITION
)

from config import (
    bot,
    HUB_CHAT_ID, PREMIUM_CHAT_ID
)
from database import db
from . import kb
import custom_logging as logs

rt = Router(name='events')


@rt.chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def event_chat_member_join(event: ChatMemberUpdated) -> None:
    """
    На данный момент нужно только для приветствия платных подписчиков при заходе в премиум чат (:data:`config.PREMIUM_CHAT_ID`).
    """
    if event.chat.id != PREMIUM_CHAT_ID or event.from_user.is_bot:
        return

    user = event.new_chat_member.user

    # Вывод
    again_text: str = '' if await db.boosty_is_active(user.id) is None else ' <i>снова.</i>' # Если человек *был* подписчиком, и снова оформился
    await event.answer(
        text=(
            f'{user.mention_html()}, здарова брадочек 😎\n'
            f'Теперь ты  <b>э л и т а</b>...{again_text}'
        ),
        reply_markup=kb.premium_chat_info(user.id)
    )

    # Пост
    # Все танцы с бубнами из-за boosty_users.user_id REFERENCES users(id).
    # Нужно и рыбку съесть, и нахуй сесть: проследить чтобы при записи в таблицу boosty_users,
    # пользователь уже существовал (is_failed_read). Если нет - создать. Если да - в конце всё же обновить данные.
    # TODO Как-то оптимизировать всё это дело
    is_failed_read: bool = False

    async def users_cru(user: User) -> None:
        """cru - create, read, update. Записывает данные пользователя в таблицу :code:`users`. Логгирует ошибку."""
        res = await db.users_create_update(user)
        if res is None:
            logs.record('bot/events.py: users_create_read_update() - cru_user(): user is None', prefix='priority')

    res = await db.users_read(user.id)
    if res is None:
        is_failed_read = True
        await users_cru(user)

    await db.boosty_create_read(res)

    if not is_failed_read:
        await users_cru(user)

@rt.chat_member(ChatMemberUpdatedFilter(LEAVE_TRANSITION))
@rt.chat_member(ChatMemberUpdatedFilter(KICKED))
async def event_chat_member_leave(event: ChatMemberUpdated) -> None:
    """
    На данный момент нужно только для прощания платных подписчиков при выходе/кике из премиум чата (:data:`config.PREMIUM_CHAT_ID`).
    """
    if event.chat.id != PREMIUM_CHAT_ID or event.from_user.is_bot:
        return

    user_id = event.old_chat_member.user.id

    # Вывод
    await event.answer(choice(('😭', '😿', '🫡', '🫣', '😨')))

    # Пост
    await db.boosty_update_is_active(user_id, False)
    await bot.set_chat_member_tag(HUB_CHAT_ID, user_id)

@rt.chat_member(ChatMemberUpdatedFilter(PROMOTED_TRANSITION))
async def event_chat_member_promoted(event: ChatMemberUpdated) -> None:
    """
    На данный момент нужно только для платных подписчиков при повышении до админа в премиум чате (:data:`config.PREMIUM_CHAT_ID`).
    """
    if event.chat.id != PREMIUM_CHAT_ID or event.from_user.is_bot:
        return

    user = event.new_chat_member.user

    await event.answer(f'{user.mention_html(user.first_name)} халявщик')
