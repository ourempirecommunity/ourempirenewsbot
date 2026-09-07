from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass, field

if TYPE_CHECKING:
    from datetime import datetime
    from aiogram.types import User, Message, InlineKeyboardMarkup

from ..bot.keyboards import (
    appeal_admin as keyboard_appeal_admin,
    appeal_new as keyboard_appeal_new
)
from .. import utils


@dataclass(frozen=True)
class AppealMessage:
    """Объект сообщения пользователя, внутри апелляции"""

    id: int
    text: str
    date_send: datetime

@dataclass
class Appeal:
    """Объект апелляции"""

    user: User
    admin_chat_message: Message
    date_create: datetime
    user_messages: list[AppealMessage] = field(default_factory=list)
    admin_messages_count: int = 0
    admin: User | None = None
    current_page: int = -1

    @property
    def text(self) -> str:
        """Оформленный текст, с инфой об апелляции"""
        admin_text = f'Разбирает {self.admin.mention_html()}' if self.admin else 'Всё ещё никто не принял'
        current_page = self.current_page + 1 if self.current_page > -1 else len(self.user_messages)
        return (
             '🆘 <b>Апелляция</b>\n'
            f'👤 От {self.user.mention_html()}\n'
            f'🆔 <code>@{self.user.id}</code>\n\n'
            f'<blockquote>{self.user_messages[self.current_page].text}</blockquote>\n'
            f'<i>Соо {current_page}/{len(self.user_messages)} от {utils.parse_date(self.user_messages[self.current_page].date_send, 'H:mm')}</i>\n\n'
             '🛡️ ' + admin_text
        )

    @property
    def reply_markup(self) -> InlineKeyboardMarkup:
        """Инлайн клавиатура, подходящая под текущее состояние жалобы (принята/не принята)"""
        return keyboard_appeal_admin(self.user.id) if self.admin else keyboard_appeal_new(self.user.id)
