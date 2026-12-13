from __future__ import annotations
from typing import TYPE_CHECKING, Literal, Any
from dataclasses import dataclass
from asyncio import gather

if TYPE_CHECKING:
    from datetime import datetime
    from aiogram.types import (
        User, Message,
        InlineKeyboardMarkup
    )
    from libapitelethon.integrations.aiogram import ApiTelethonAiogram
    from models import (
        Appeal, AppealMessage,
        Restriction
    )
    from repositories import (
        RepositoryAppealsMessages,
        RepositoryRestrictions
    )
    from typedefs import UserId

from config import CACHE_MAXIMUM_SIZE
from utils import none, parse_date
from enums import AppealStatus, AppealMessageSender


_cache_appeal_rich_messages_separated: dict[str, tuple[list[AppealMessage], list[AppealMessage] | None, list[AppealMessage] | None]] = {}
# _cache_appeal_rich_status: dict[str, str] = {}
# _cache_appeal_rich_text: dict[str, tuple[str, str]] = {}
# _cache_appeal_rich_reply_markup: dict[str, tuple[InlineKeyboardMarkup | None, InlineKeyboardMarkup | None]] = {}
# Слишком тяжело хранить столько кэша, с учётом того,
# что методы text и reply_markup возвращают разный результат, в зависимости от параметра caller.
# Возможно потом (TODO ??)


@dataclass(slots=True, frozen=True)
class AppealRich:
    id: str
    """Уникальный идентефикатор апелляции"""
    user: User
    """Пользлватель, который подал апелляцию"""
    admin: User | None
    """Администратор, разбирающий апелляцию"""
    status: str
    """Статус апелляции (:class:`enums.AppealStatus`)"""
    messages: list[AppealMessage]
    """Сообщения"""
    current_page: int
    """Текущее просматриваемое сообщение"""
    admin_chat_message: Message
    """Ссылка на сообщение в админ чате об апелляции"""
    timeout_restriction: Restriction | None
    """Если выдан таймаут, то наказание"""
    register_date: datetime
    """Дата создания апелляции"""

    @property
    def id_display(self) -> str:
        """#:data:`id`"""
        return '#' + self.id

    @property
    def status_text(self) -> str:
        """Статус/результат апелляции и связанный с ней админ, в виде красочной строки, готовой к выводу"""
        result: str = '❓ Неопределённое состояние (ошибка)'

        if self.status == AppealStatus.SENDED:
            result = '‼️ Всё ещё никто не разбирает'
        elif self.status == AppealStatus.TAKEN:
            # Статус 'TAKEN' может быть только у апелляций с привязанным администратором
            result = '🛡️ Разбирает ' + self.admin.mention_html() # type: ignore[reportOptionalMemberAccess]
        elif self.status in (AppealStatus.DENIED, AppealStatus.TIMEOUTED):
            # Статус 'DENIED' или 'TIMEOUTED' может быть только у апелляций с привязанным администратором
            result = '🛡️ Вынес решение ' + self.admin.mention_html() + '\n' # type: ignore[reportOptionalMemberAccess]
            if self.status == AppealStatus.DENIED:
                result += '🚫 Отказ без разбора'
            else:
                # Статус 'TIMEOUTED' может быть только у апелляций с существующим наказанием
                result += '👟 Таймаут ' + self.timeout_restriction.id_display # type: ignore[reportOptionalMemberAccess]
                result += ' (<code>наказание ' + self.timeout_restriction.id_display + '</code>)' # type: ignore[reportOptionalMemberAccess]
        elif self.status in (AppealStatus.FORGIVED, AppealStatus.REJECTED):
            # Статус 'FORGIVED' или 'REJECTED' может быть только у апелляций с привязанным администратором
            result = '🛡️ Разбирал ' + self.admin.mention_html() + '\n' # type: ignore[reportOptionalMemberAccess]
            if self.status == AppealStatus.FORGIVED:
                result += '✅ Прощение'
            else:
                result += '🚫 Отказ'

        return result

    @property
    def statistics_text(self) -> str:
        """Статистика по сообщениям в апелляции и её длительности, в виде красочной строки, готовой к выводу"""
        result = f'⌛ Продлилась <b>' + parse_date(self.register_date, as_timedeta=True) + '</b>\n💬 '
        messages_text: list[str] = []

        messages_from_user, messages_from_admin, messages_from_bot = self.messages_separated()

        messages_text.append(f'<b>{len(messages_from_user)}</b> сообщений от апеллянта')
        if messages_from_admin:
            messages_text.append(f'<b>{len(messages_from_admin)}</b> от модератора')
        if messages_from_bot:
            messages_text.append(f'<b>{len(messages_from_bot)}</b> системных сообщений')

        return result + ', '.join(messages_text)

    def _clear_cache(self) -> None:
        global _cache_appeal_rich_messages_separated

        if TYPE_CHECKING:
            v: dict[str, Any]

        for v in globals().values():
            if len(v) >= CACHE_MAXIMUM_SIZE:
                # Нахождение первого (то бишь самого старого) элемента в словаре (next(iter()))
                # и его удаление (pop())
                v.pop(next(iter(v)))


    def messages_separated(self) -> tuple[list[AppealMessage], list[AppealMessage] | None, list[AppealMessage] | None]:
        """
        Разделяет общий :data:`messages` на три "потока", под каждого отправителя из :class:`enums.AppealMessageSender`.

        * 0 - сообщения пользователя;
        * 1 - сообщения администратора;
        * 2 (-1) - сообщения бота.

        Есть кэширование.
        """
        global _cache_appeal_rich_messages_separated
        if self.id in _cache_appeal_rich_messages_separated:
            return _cache_appeal_rich_messages_separated[self.id]

        messages_from_user: list[AppealMessage] = [v for v in self.messages if v.sender == AppealMessageSender.USER]
        messages_from_admin: list[AppealMessage] | None = [v for v in self.messages if v.sender == AppealMessageSender.ADMIN]
        messages_from_bot: list[AppealMessage] | None = [v for v in self.messages if v.sender == AppealMessageSender.BOT]

        if not messages_from_admin: messages_from_admin = None
        if not messages_from_bot: messages_from_bot = None

        result = messages_from_user, messages_from_admin, messages_from_bot
        _cache_appeal_rich_messages_separated[self.id] = result
        return result

    def text(self, caller: Literal[AppealMessageSender.USER, AppealMessageSender.ADMIN]) -> str:
        """
        Красочный текст со всей информацией об апелляции, готовый к выводу.

        :param Literal[:data:`enums.AppealMessageSender.USER`, :data:`enums.AppealMessageSender.ADMIN`] caller:
            От чьего лица просматривается апелляция. От этого зависит подсчёт общего кол-ва сообщений и выводимый текст текущего просматриваемого сообщения.
        """
        messages_from_user, messages_from_admin, messages_from_bot = self.messages_separated()
        messages: list[AppealMessage] = messages_from_user if caller == AppealMessageSender.ADMIN else messages_from_admin if messages_from_admin else [] # FIXME ??
        if messages_from_bot:
            messages += messages_from_bot
        messages_qty: int = len(messages)
        current_page: int = messages_qty if self.current_page == -1 else self.current_page + 1

        result = (
            f'🆘 <b>Апелляция {self.id_display}</b>\n'
            f'👤 От {self.user.mention_html()}\n'
            f'🆔 <code>@{self.user.id}</code>\n\n'
            f'<blockquote>{messages[current_page].text}</blockquote>\n'
            f'<i>Соо {current_page}/{messages_qty} от {parse_date(messages[current_page].register_date, 'H:mm')}</i>\n\n'
        )
        result += self.status_text + '\n\n'
        result += self.statistics_text
        return result

    def reply_markup(self, user_id: UserId, caller: Literal[AppealMessageSender.USER, AppealMessageSender.ADMIN]) -> InlineKeyboardMarkup | None:
        """
        Клавиатура, подходящая под статус жалобы.
        """
        from bot.keyboards import (
            appeal_pages_navigation,
            appeal_sended, appeal_taken,
            appeal_react
        ) # Lazy Imports Antipattern FIXME
        # bot.handlers импортирует services.ServiceAppeals -> services.ServiceAppeals импортирует dtos.AppealRich -> dtos.AppealRich испортирует bot.keyboards

        result: InlineKeyboardMarkup | None = None

        if caller == AppealMessageSender.USER:
            if self.status == AppealStatus.TAKEN and self.messages_separated()[1]:
                result = appeal_react(user_id)
        else:
            if self.status == AppealStatus.SENDED:
                result = appeal_sended(user_id)
            elif self.status == AppealStatus.TAKEN:
                result = appeal_taken(user_id)
            else:
                result = appeal_pages_navigation(user_id)

        return result


@dataclass(slots=True, frozen=True)
class AppealRichFactory:
    tl: ApiTelethonAiogram
    repo_appeals_messages: RepositoryAppealsMessages
    repo_restrictions: RepositoryRestrictions

    async def build(self, appeal: Appeal, admin_chat_message: Message) -> AppealRich:
        user, admin, messages, restriction = await gather(
            self.tl.get_user_aiogram(appeal.user_id),
            self.tl.get_user_aiogram(appeal.admin_id) if appeal.admin_id is not None else none(),
            self.repo_appeals_messages.readall(appeal_id=appeal.id),
            self.repo_restrictions.read(id=appeal.timeout_restriction_id) if appeal.timeout_restriction_id is not None else none(),
        )

        return AppealRich(
            id=appeal.id,
            user=user,
            admin=admin,
            status=appeal.status,
            messages=messages,
            current_page=-1,
            admin_chat_message=admin_chat_message,
            timeout_restriction=restriction,
            register_date=appeal.register_date
        )