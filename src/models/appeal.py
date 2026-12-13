from __future__ import annotations

from .base import DatabaseObjectBase
from typedefs import UserId


class Appeal(DatabaseObjectBase):
    id: str
    """Уникальный идентефикатор апелляции"""
    user_id: UserId
    """UID пользлвателя, который подал апелляцию"""
    admin_id: UserId | None
    """UID администратора, разбиравшего(ющий) апелляцию"""
    status: str
    """Статус апелляции (:class:`enums.AppealStatus`)"""
    messages_qty: int
    """Количество сообщений"""
    user_private_message_url: str
    admin_chat_message_url: str
    """Ссылка на сообщение в админ чате об апелляции"""
    timeout_restriction_id: str | None
    """Если выдан таймаут, то ID наказания"""

    @property
    def id_display(self) -> str:
        """#:data:`id`"""
        return '#' + self.id

class AppealMessage(DatabaseObjectBase):
    """Объект сообщения, внутри апелляции"""

    id: int
    """Уникальный идентефикатор сообщения внутри апелляции"""
    appeal_id: str
    """ID связанной апеляции"""
    message_id: int
    """ID сообщения по счёту внутри апелляции"""
    sender: str
    """Отправитель сообщения (:class:`enums.AppealMessageSender`)"""
    text: str
    """Текст сообщения"""
    emoji_reaction: str | None
    """Реакция, поставленная на сообщение"""
    is_removed: bool
    """Было ли сообщение удалено?"""