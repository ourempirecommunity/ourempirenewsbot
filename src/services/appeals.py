from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aiogram import Bot
    from aiogram.types import User
    from typedefs import UserId
    from models import Restriction

from .base import ServiceBase
from repositories import (
    RepositoryAppeals, RepositoryAppealsMessages,
    RepositoryRestrictions
)
from dtos import AppealRich, AppealRichFactory
from config import CHAT_ID_ADMIN, CHAT_ID_ADMIN_APPEAL_THREAD
from enums import AppealStatus, AppealMessageSender, RestrictionType
from utils import parse_date, nohtml


class ServiceAppeals(ServiceBase[RepositoryAppeals]):
    def __init__(
        self,
        repo: RepositoryAppeals,
        repo_messages: RepositoryAppealsMessages,
        appeal_rich_factory: AppealRichFactory,
        bot: Bot
    ) -> None:
        self.repo = repo
        self.messages = repo_messages
        self._appeal_rich_factory = appeal_rich_factory
        self._bot = bot
        self._active_appeals: dict[UserId, AppealRich] = {}

    async def load_active_appeals(self) -> dict[UserId, AppealRich]:
        if self._active_appeals:
            return self._active_appeals

        active_appeals = await self.repo.readall(status=AppealStatus.SENDED)
        active_appeals += await self.repo.readall(status=AppealStatus.TAKEN)

        for active_appeal in active_appeals:
            self._active_appeals[active_appeal.user_id] = await self._appeal_rich_factory.build(active_appeal, ...) # TODO Добавить в libapitelethon метод, для получения сообщения из URL

        return self._active_appeals

    def _is_have_appeal(self, user_id: UserId) -> bool:
        return user_id in self._active_appeals

    async def _is_have_restriction(self, user_id: UserId) -> Restriction | None:
        # Репозиторий с наказаниями нужен всего один раз и в одном месте,
        # поэтому get_container(), а не фабрика или т.п.
        from di import get_container # Lazy Import Antipattern FIXME
        repo_restrictions = await get_container().get(RepositoryRestrictions)

        restriction = await repo_restrictions.read(
            user_id=user_id,
            type=RestrictionType.APPEAL,
            is_active=True
        )

        return restriction


    def active_appeals_text(self, user_id: UserId | None) -> str:
        text_appeals_list: list[str] = []

        if user_id:
            if not self._is_have_appeal(user_id):
                return '✅ <b>У этого пользователя нет активных апелляций.</b> Он молодец! <tg-spoiler><i>(наверное)</i></tg-spoiler>'

            appeal = self._active_appeals[user_id]
            text: str = appeal.user.full_name + ' подавал апелляцию ' + parse_date(appeal.register_date, 'd MMMM')
            include_thread_id: bool = True if CHAT_ID_ADMIN_APPEAL_THREAD else False
            return f'<a href="{appeal.admin_chat_message.get_url(include_thread_id=include_thread_id)}">{text}</a>'

        if not list(self._active_appeals.values()):
            return '✅ <b>Нет активных апелляций.</b> Так держать!'

        for appeal in list(self._active_appeals.values()):
            text_appeals_list.append(f'<a href="{appeal.admin_chat_message.get_url(include_thread_id=True)}">От {appeal.user.full_name}</a> ')
            text_appeals_list[-1] += '- ' + parse_date(appeal.register_date, 'd.MM')

        text_appeals_list.append('\nℹ️ <b>Напоминание:</b> в апелляции модератор всегда остаётся анонимным.')
        return '\n'.join(text_appeals_list)

    async def create_warning(self, user_id: UserId) -> str:
        await self.load_active_appeals()

        if self._is_have_appeal(user_id):
            appeal_rich = self._active_appeals[user_id]
            return f'✋ У Вас уже есть активная апелляция - #{appeal_rich.id_display}'

        restriction = await self._is_have_restriction(user_id)
        if restriction:
            return f'✋ <b>Вам выдан запрет на подачу новых апелляций.</b>\nУзнать подробнее можно командой - <code>наказание {restriction.id_display}</code>'

        return (
            '🆘 <b>Подача апелляции на снятие наказания</b>\n\n'
            'Апелляцию примет один из модераторов. После этого вы начнёте диалог (через бота), '
            'где Ваша цель - уточнить наказание (попробуйте ввести команду <code>мои наказания</code>) '
            'и объяснить почему Вам должны его снять. '
            'Например можно попытаться доказать, что оно несправедливое. Или сослаться на то, что оно действуте уже очень долго.\n\n'
            'До конца жалобы модератор будет оставаться анонимным, но будет видеть Вас.\n'
            'Если модератор ведёт себя неадекватно, или раскрывает свою личность - это нарушение правил. '
            'Для подачи жалобы на модератора напишите в ЛС @vkuskiy.\n\n'
            'При ложном вызове этой команды, Вам будет выдано наказание.'
        )
        # Клавиатура подтверждения должна быть предоставлена в bot.handlers;
        # Клавиатура - bot.keyboards.appeal_send.
        # Текст с просьбой написать первое сообщение находится в bot.callbacks.callback_appeal_send().

    async def create(self, *, user: User, first_message_text: str) -> tuple[str, AppealRich]:
        first_message_text = nohtml(first_message_text)

        admin_chat_message = await self._bot.send_message(
            chat_id=CHAT_ID_ADMIN,
            message_thread_id=CHAT_ID_ADMIN_APPEAL_THREAD,
            text=(
                f'🆘 <b>Загрузка апелляции от {user.mention_html()}</b>\n'
                f'🆔 <code>@{user.id}</code>\n\n'
                f'<blockquote>{first_message_text}</blockquote>\n\n'
                '‼️ Обычно загрузка занимает не больше пары секунд.\n'
                'Если прошло уже больше, то вероятно произошла ошибка.'
            )
        )

        include_thread_id: bool = True if CHAT_ID_ADMIN_APPEAL_THREAD else False
        appeal = await self.repo.create(
            user_id=user.id,
            # Message().get_url возвращает None только если сообщение находится в личном или групповом чате,
            # а админ чат обязан был суперчатом
            admin_chat_message_url=admin_chat_message.get_url(include_thread_id=include_thread_id) # type: ignore[reportArgumentType]
        )

        await self.messages.send(appeal.id, AppealMessageSender.USER, first_message_text)

        appeal_rich = await self._appeal_rich_factory.build(appeal, admin_chat_message)
        self._active_appeals[user.id] = appeal_rich
        await admin_chat_message.edit_text(
            text=appeal_rich.text(AppealMessageSender.ADMIN),
            reply_markup=appeal_rich.reply_markup(user.id, AppealMessageSender.ADMIN)
        )
        return (
            '☑️ <b>Апелляция отправлена.</b> Ожидайте пока её примут, обычно это происходит почти сразу.\n'
            'Можно продолжить писать - новые сообщения тоже будут пересылаться, даже если апелляция пока не принята.'
        ), appeal_rich