# type: ignore

from __future__ import annotations
from typing import TYPE_CHECKING, Annotated, Match

if TYPE_CHECKING:
    from aiogram.types import (
        User, Message,
        ChatIdUnion
    )
    from aiogram.fsm.context import FSMContext
    from libapitelethon.integrations.aiogram import ApiTelethonAiogram
    from typedefs import UserId
    from dtos import AppealRich

from aiogram import Router, F
from aiogram.types import ReactionTypeEmoji
from aiogram.filters import Command
from aiogram.enums import ChatType
from dishka import FromDishka

from config import CHAT_USERNAME_HUB, CHAT_ID_ADMIN, CHAT_ID_BOOSTY
from .keyboards import appeal_send
from .fsm import Appeal as FSMAppeal
#from enums import RestrictionType
import services
import patterns


rt = Router(name='handlers')


@rt.message(Command('start', ignore_case=True))
async def command_start(message: Message) -> None:
    chat = message.chat
    local_commands: list[str] = []

    if chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        if chat.id == CHAT_ID_BOOSTY:
            local_commands.append('<code>я олд</code> — Техническая команда. Рекомендуется ввести, если ты состоишь в чате ещё до добавления меня (Нишки).') # message_im_old()
            local_commands.append(f'<code>дай тег</code> — Установить себе особый тег в <a href="https://t.me/{CHAT_USERNAME_HUB}">Хабе</a>.') # message_give_tag()
            local_commands.append(f'<code>убери тег</code> — Убрать себе особый тег в <a href="https://t.me/{CHAT_USERNAME_HUB}">Хабе</a>.') # message_remove_tag()

        if chat.id == CHAT_ID_ADMIN:
            local_commands.append('<code>апелляции</code> — Список всех нерешённых апелляций.') # message_appeals()

    elif chat.type == ChatType.PRIVATE:
        local_commands.append('/wiki — Вики OEшечки.') # command_wiki()
        local_commands.append('/appeal — Подать апелляцию на снятие наказания.') # command_appeal()

    await message.reply(text=(
        '🆔 <b>Глобальные команды:</b>\n'
        '/start — Список всех доступных команд <i>(ты здесь)</i>\n' # command_start() (эта функция)
        '<code>бот</code> — Поставлю реакцию на твоё соо, таким образом сигнализируя о том, что я работаю\n\n' # message_ping()
        '*️⃣ <b>Локальные команды <i>(работают только в этом чате)</i>:</b>\n' +
        '\n'.join(local_commands)
    ))

@rt.message(F.text.casefold() == 'бот')
async def message_ping(message: Message) -> None:
    await message.react([ReactionTypeEmoji(emoji='🫡')])


@rt.message(F.chat.id == CHAT_ID_ADMIN, F.text.regexp(patterns.PATTERN_ACTIVE_APPEALS))
async def message_active_appeals(message: Message, appeals: Annotated[services.ServiceAppeals, FromDishka()]) -> None:
    await message.reply(appeals.active_appeals_text())
#   ^
#   | Родственные команды
#   V
@rt.message(F.chat.id == CHAT_ID_ADMIN, F.text.regexp(patterns.PATTERN_ACTIVE_APPEAL_USER))
async def message_active_appeal_user(
    message: Message,
    appeals: Annotated[services.ServiceAppeals, FromDishka()],
    tl: Annotated[ApiTelethonAiogram, FromDishka()]
) -> None:
    match: Match[str] | None = patterns.PATTERN_ACTIVE_APPEAL_USER.match(message.text)
    user_id_or_username: ChatIdUnion = match.group(2)

    if user_id_or_username.isdigit():
        user_id: UserId = int(user_id_or_username)
    else:
        user_id: UserId = await tl.get_user_id(user_id_or_username)

    await message.reply(appeals.active_appeals_text(user_id))

@rt.message(F.chat.id == CHAT_ID_ADMIN, F.text.regexp(patterns.PATTERN_CONTINUE_APPEAL))
@rt.message(F.chat.type == ChatType.PRIVATE, F.text.regexp(patterns.PATTERN_CONTINUE_APPEAL))
async def message_continue_appeal(message: Message, appeals: Annotated[services.ServiceAppeals, FromDishka()]) -> None:
    match: Match[str] | None = patterns.PATTERN_CONTINUE_APPEAL.match(message.text)
    appeal_id: str = match.group(1)

    await appeals.load_active_appeals()
    ... # TODO Написать систему, которая позволить вернуться к апелляции, если бот перезагрузился

@rt.message(Command('appeal', ignore_case=True), F.chat.type == ChatType.PRIVATE)
async def command_appeal_warning(message: Message, appeals: Annotated[services.ServiceAppeals, FromDishka()]) -> None:
    # Точка входа

    await message.reply(
        text=await appeals.create_warning(message.from_user.id),
        reply_markup=appeal_send
    )

    if TYPE_CHECKING:
        # Продолжение:
        from .callbacks import callback_appeal_send

async def message_appeal_user_first_message(message: Message, state: FSMContext, appeals: Annotated[services.ServiceAppeals, FromDishka()]) -> None:
    data = await state.get_data()
    user: User = message.from_user
    first_message_text: str = message.text
    bot_message_warning: Message = data['bot_message_warning']

    text, appeal = await appeals.create(
        user=user,
        first_message_text=first_message_text
    )

    await state.update_data(
        first_message=False,
        bot_message_warning=None,
        appeal=appeal
    )

    await bot_message_warning.edit_text(f'🆘 --- <b>Начало апелляции {appeal.id_display}</b> ---')
    await message.reply(text)
#   ^
#   | Родственные команды
#   V
@rt.message(FSMAppeal.user_message, F.chat.type == ChatType.PRIVATE)
async def fsm_appeal_user_message(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    user = message.from_user

    if data.get('first_message', False):
        return await message_appeal_user_first_message(message, state)

    appeal: AppealRich = data['appeal']


# @rt.message(F.text == 'ага')
# async def aga(message: Message, tl: Annotated[ApiTelethonAiogram, FromDishka()], restrictions: Annotated[ServiceRestrictions, FromDishka()]) -> None:
#     user_id: int = message.from_user.id

#     active_restrictions = await restrictions.repo.readall(
#         user_id=user_id,
#         type=RestrictionType.APPEAL,
#         is_active=True
#     )

#     if active_restrictions:
#         restriction = active_restrictions[0]
#         text: str = restriction.id
#         await message.reply(text)

#     await message.reply('OK')

#     from utils import datetime_now, fromtimestamp
#     await restrictions.repo.create(
#         user_id=user_id,
#         admin_id=await tl.get_user_id('vkuskiy'),
#         type=RestrictionType.APPEAL,
#         reason='Ага',
#         until_date=fromtimestamp(datetime_now().timestamp() + 60.0)
#     )
#     await message.reply('Heh)')