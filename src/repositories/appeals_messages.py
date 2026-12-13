from __future__ import annotations
from typing import Literal
from dataclasses import dataclass

from .base import RepositoryBase
from models import AppealMessage
from utils import datetime_now
from errors import DatabaseBaseError
from enums import AppealMessageSender


@dataclass(frozen=True)
class RepositoryAppealsMessages(RepositoryBase[AppealMessage]):
    _table_name = 'appeals_messages'
    _model = AppealMessage

    async def send(
        self,
        appeal_id: str,
        sender: str,
        text: str
    ) -> bool:
        register_date = datetime_now().timestamp()

        try:
            message_id_row = await self.execute(
                do_returning=True,
                do_model_validating=False,
                sql='SELECT messages_qty FROM appeals WHERE id = ?',
                parameters=(appeal_id,)
            )
            message_id: int = message_id_row[-1]['messages_qty'] + 1

            result = await self.insert(
                do_returning=True,
                appeal_id=appeal_id,
                message_id=message_id,
                sender=sender,
                text=text,
                register_date=register_date
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def react(
        self,
        appeal_id: str,
        message_id: int,
        new_emoji_reaction: str
    ) -> bool:
        try:
            result = await self.update(
                {'appeal_id': appeal_id, 'message_id': message_id},
                emoji_reaction=new_emoji_reaction,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def remove(self, appeal_id: str, message_id: str, deleter: str) -> bool:
        new_text: str = 'Сообщение было удалено '
        match deleter:
            case AppealMessageSender.USER:
                new_text += 'апеллянтом'
            case AppealMessageSender.ADMIN:
                new_text += 'администратором'
            case _:
                new_text += 'ботом (вероятно)'
        new_text += '.'

        new_sender: str = AppealMessageSender.BOT
        new_emoji_reaction: None = None
        is_removed: Literal[True] = True

        try:
            result = await self.update(
                {'appeal_id': appeal_id, 'message_id': message_id},
                text=new_text,
                sender=new_sender,
                emoji_reaction=new_emoji_reaction,
                is_removed=is_removed,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)