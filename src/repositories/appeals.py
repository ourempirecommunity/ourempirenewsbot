from __future__ import annotations
from typing import TYPE_CHECKING, Literal
from dataclasses import dataclass

if TYPE_CHECKING:
    from typedefs import UserId

from config import DATABASE_APPEALS_ID_NBYTES
from utils import token_urlsafe, datetime_now
from .base import RepositoryBase
from models import Appeal
from errors import DatabaseBaseError


@dataclass(frozen=True)
class RepositoryAppeals(RepositoryBase[Appeal]):
    _table_name = 'appeals'
    _model = Appeal

    async def create(
        self,
        *,
        user_id: UserId,
        admin_chat_message_url: str
    ) -> Appeal:
        taken_ids = await self.get_ids()
        while True:
            id = token_urlsafe(DATABASE_APPEALS_ID_NBYTES)
            if id not in taken_ids:
                break

        register_date = datetime_now().timestamp()

        try:
            result = await self.insert(
                do_returning=True,
                id=id,
                user_id=user_id,
                admin_chat_message_url=admin_chat_message_url,
                register_date=register_date
            )
        except DatabaseBaseError:
            raise
        else:
            return result[0]

    async def get_ids(self) -> list[str]:
        try:
            result = await self.readall('id')
        except DatabaseBaseError:
            raise
        else:
            return [v['id'] for v in result]

    async def update_admin_id(self, id: str, new_admin_id: UserId) -> bool:
        try:
            result = await self.update(
                {'id': id},
                admin_id=new_admin_id,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def update_status(
        self,
        id: str,
        new_status: Literal[
            'TAKEN',
            'DENIED',
            'TIMEOUTED',
            'FORGIVED',
            'REJECTED'
        ]
    ) -> bool:
        try:
            result = await self.update(
                {'id': id},
                status=new_status,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def sync_messages_qty(self, id: str) -> bool:
        try:
            result = await self.execute(
                do_returning=False,
                do_model_validating=False,
                sql=(
                    """
                    UPDATE TableName
                    SET messages_qty = (
                        SELECT COUNT(*)
                        FROM appeals_messages
                        WHERE appeals_messages.appeal_id = TableName.id
                    )
                    WHERE id = ?
                    """
                ),
                parameters=(id,)
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def update_timeout_restriction_id(self, id: str, timeout_restriction_id: str) -> bool:
        try:
            result = await self.update(
                {'id': id},
                timeout_restriction_id=timeout_restriction_id,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)