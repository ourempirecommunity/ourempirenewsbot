from __future__ import annotations
from typing import TYPE_CHECKING
from random import choice

if TYPE_CHECKING:
    from aiogram.types import ChatMemberUpdated

from aiogram import Router, F
from aiogram.filters import (
    ChatMemberUpdatedFilter,
    JOIN_TRANSITION, LEAVE_TRANSITION, PROMOTED_TRANSITION
)

from ..config import (
    bot,
    HUB_CHAT_ID, PREMIUM_CHAT_ID
)
from ..singleton import get_db
from . import keyboards as kb

rt = Router(name='events')


@rt.chat_member(
    F.chat.id == PREMIUM_CHAT_ID,
    F.from_user.is_bot == False,
    ChatMemberUpdatedFilter(JOIN_TRANSITION)
)
async def event_chat_member_join(event: ChatMemberUpdated) -> None:
    """
    На данный момент нужно только для приветствия платных подписчиков при заходе в премиум чат (:data:`config.PREMIUM_CHAT_ID`).
    """
    user = event.new_chat_member.user
    db = get_db()

    if not await db.users.create_update(user):
        return
    if await db.boosty_users.create_read(user) is None:
        pass

    # Вывод
    again_text: str = ' <i>снова.</i>' if await db.boosty_users.is_active(user.id) else '' # Если человек *был* подписчиком, и снова оформился
    await event.answer(
        text=(
            f'{user.mention_html()}, здарова брадочек 😎\n'
            f'Теперь ты  <b>э л и т а</b>...{again_text}'
        ),
        reply_markup=kb.premium_chat_info(user.id)
    )

@rt.chat_member(
    F.chat.id == PREMIUM_CHAT_ID,
    F.from_user.is_bot == False,
    ChatMemberUpdatedFilter(LEAVE_TRANSITION)
)
async def event_chat_member_leave(event: ChatMemberUpdated) -> None:
    """
    На данный момент нужно только для прощания платных подписчиков при выходе из премиум чата (:data:`config.PREMIUM_CHAT_ID`).
    """
    user_id = event.old_chat_member.user.id
    db = get_db()

    await db.boosty_users.update_is_active(user_id, False)
    await bot.set_chat_member_tag(HUB_CHAT_ID, user_id)

    # Вывод
    await event.answer(choice(('😭', '😿', '🫡', '🫣', '😨')))

@rt.chat_member(
    F.chat.id == PREMIUM_CHAT_ID,
    F.from_user.is_bot == False,
    ChatMemberUpdatedFilter(PROMOTED_TRANSITION)
)
async def event_chat_member_promoted(event: ChatMemberUpdated) -> None:
    """
    На данный момент нужно только для платных подписчиков при повышении до админа в премиум чате (:data:`config.PREMIUM_CHAT_ID`).
    """
    user = event.new_chat_member.user
    db = get_db()

    await event.answer(f'{user.mention_html(user.first_name)} халявщик')

    await db.users.create_update(user)
