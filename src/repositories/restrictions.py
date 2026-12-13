from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from datetime import datetime
    from typedefs import UserId

from config import DATABASE_RESTRICTIONS_ID_NBYTES
from utils import datetime_now, token_urlsafe, fromtimestamp
from .base import RepositoryBase
from models import Restriction
from errors import DatabaseBaseError


@dataclass(frozen=True)
class RepositoryRestrictions(RepositoryBase[Restriction]):
    _table_name = 'restrictions'
    _model = Restriction

    async def create(
        self,
        *,
        user_id: UserId,
        admin_id: UserId,
        type: str,
        reason: str,
        until_date: datetime | None
    ) -> bool:
        taken_ids = await self.get_ids()
        while True:
            id = token_urlsafe(DATABASE_RESTRICTIONS_ID_NBYTES)
            if id not in taken_ids:
                break

        register_date = datetime_now().timestamp()

        try:
            result = await self.insert(
                do_returning=False,
                id=id,
                user_id=user_id,
                admin_id=admin_id,
                type=type,
                reason=reason,
                until_date=until_date,
                register_date=register_date
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def get_ids(self) -> list[str]:
        try:
            result = await self.readall('id')
        except DatabaseBaseError:
            raise
        else:
            return [v['id'] for v in result]

    async def get_register_date(self, id: str) -> datetime | None:
        try:
            result = await self.read(
                'register_date',
                id=id
            )
        except DatabaseBaseError:
            raise
        else:
            if result:
                return fromtimestamp(result['register_date'])
            else:
                return None

    async def update_reason(self, id: str, new_reason: str) -> bool:
        try:
            result = await self.update(
                {'id': id},
                reason=new_reason,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def update_reason_forgive(self, id: str, new_reason_forgive: str) -> bool:
        try:
            result = await self.update(
                {'id': id},
                reason_forgive=new_reason_forgive,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def update_is_active(self, id: str, new_is_active: bool) -> bool:
        try:
            result = await self.update(
                {'id': id},
                is_active=new_is_active,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def update_until_date(self, id: str, new_until_date: datetime | None) -> bool:
        new_until_date_timestamp: float | None = None if new_until_date is None else new_until_date.timestamp()
        try:
            result = await self.update(
                {'id': id},
                until_date=new_until_date_timestamp,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def delete_restriction(self, id: str) -> bool:
        try:
            result = await self.delete(
                do_returning=False,
                id=id
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)


    async def delete_expired(self) -> int:
        reason_forgive: str = 'Истекло'
        now_timestamp: float = datetime_now().timestamp()

        try:
            result = await self.execute(
                do_returning=False,
                do_model_validating=False,
                sql=(
                    """
                    UPDATE TableName
                    SET reason_forgive = ?, is_active = FALSE
                    WHERE is_active = TRUE AND until_date IS NOT NULL AND until_date <= ?
                    """
                ),
                parameters=(reason_forgive, now_timestamp)
            )
        except DatabaseBaseError:
            raise
        else:
            return result

    async def sync_activity(self) -> int:
        """
        Наказание активно тогда и только тогда, когда причина прощения не указана.
        """
        try:
            activated = await self.update(
                {'is_active': True, 'reason_forgive': None},
                is_active=True,
                do_returning=False
            )

            deactivated = await self.execute( # execute, а не update, из-за условия `NOT NULL`
                do_returning=False,
                do_model_validating=False,
                sql=(
                    """
                    UPDATE TableName
                    SET is_active = FALSE
                    WHERE is_active = TRUE AND reason_forgive IS NOT NULL
                    """
                )
            )
        except DatabaseBaseError:
            raise
        else:
            return activated + deactivated