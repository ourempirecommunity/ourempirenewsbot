from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aiogram.types import Message

from aiogram import Router, F
from aiogram.types import ReactionTypeEmoji
from aiogram.filters import Command
from aiogram.enums import ChatType

from config import (
    CHAT_USERNAME_HUB, CHAT_ID_ADMIN, CHAT_ID_BOOSTY
)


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