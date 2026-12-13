# type: ignore

from __future__ import annotations
from typing import TYPE_CHECKING, Annotated, Match

if TYPE_CHECKING:
    from aiogram.types import (
        CallbackQuery,
        ChatIdUnion
    )
    from aiogram.fsm.context import FSMContext
    from libapitelethon.integrations.aiogram import ApiTelethonAiogram
    from typedefs import UserId

from aiogram import Router, F
from aiogram.types import ReactionTypeEmoji
from aiogram.filters import Command
from aiogram.enums import ChatType
from dishka import FromDishka

from config import CHAT_USERNAME_HUB, CHAT_ID_ADMIN, CHAT_ID_BOOSTY
from .fsm import Appeal as FSMAppeal
#from enums import RestrictionType
import services
#import patterns


rt = Router(name='callbacks')


@rt.callback_query(F.data == 'cancel')
async def callback_cancel(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.delete()
    if callback.message.reply_to_message:
        await callback.message.reply_to_message.delete()


@rt.callback_query(F.data == 'appeal_send')
async def callback_appeal_send(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(FSMAppeal.user_message)
    await state.update_data(
        first_message=True,
        bot_message_warning=callback.message
    )

    await callback.message.edit_text(text=(
        '🆘 <b>Подача апелляции на снятие наказания</b>\n\n'
        'Напишите первое сообщение.\n'
        'К сожалению, пока что прикреплять фото, видео, документы нельзя, они будут игнорироваться.\n'
        'Можно удалять последнее и предпоследнее сообщения. Для этого напишите '
        '<code>удалить последнее сообщение</code> и <code>удалить предпоследнее сообщение</code>'.
    ))

    if TYPE_CHECKING:
        # Продолжение:
        from .handlers import fsm_appeal_user_message # Пересылает сюда, но потом...
        from .handlers import message_appeal_user_first_message # ...но потом сразу сюда, так как state data first_message равен True

@rt.callback_query(F.data.startswith('appeal_'))
async def callback_appeal(callback: CallbackQuery, appeals: Annotated[services.ServiceAppeals, FromDishka()]) -> None:
    ...