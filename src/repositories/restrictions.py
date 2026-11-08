from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from libapitelethon.types import UserId
    from typedefs import Timestamp
    from constants.enums import RestrictionType

from config import RESTRICTIONS_ID_NBYTES
from utils import datetime_now, token_urlsafe
from dtos import ResultDatabaseRequest
from database.repositories.base import RepositoryBase
from constants.database import INTERNAL_SERVER_ERROR


class RepositoryRestrictions(RepositoryBase):
    _table_name = 'restrictions'

    @staticmethod
    def _columns_where_restriction_id(restriction_id: str) -> dict[str, str]:
        return {'id': restriction_id}


    async def create(
        self,
        user_id: UserId,
        admin_id: UserId,
        restriction_type: RestrictionType,
        reason: str,
        until_date: Timestamp | None
    ) -> ResultDatabaseRequest:
        restriction_id = token_urlsafe(RESTRICTIONS_ID_NBYTES)
        type_value: str = restriction_type.value.upper()
        register_date: Timestamp = datetime_now().timestamp()

        result = await self.insert(
            columns_returning=['register_date'],
            id=restriction_id,
            user_id=user_id,
            admin_id=admin_id,
            type=type_value,
            reason=reason,
            until_date=until_date,
            register_date=register_date
        )
        return result[-1]

    async def get_register_date(self, restriction_id: str) -> ResultDatabaseRequest:
        return await self.read(
            columns_select=['register_date'],
            id=restriction_id
        )


    async def update_reason(self, restriction_id: str, new_reason: str) -> ResultDatabaseRequest:
        return await self.update(
            columns_where=self._columns_where_restriction_id(restriction_id),
            reason=new_reason
        )

    async def update_reason_forgive(self, restriction_id: str, new_reason_forgive: str) -> ResultDatabaseRequest:
        return await self.update(
            columns_where=self._columns_where_restriction_id(restriction_id),
            reason_forgive=new_reason_forgive
        )

    async def update_is_active(self, restriction_id: str, new_is_active: bool) -> ResultDatabaseRequest:
        return await self.update(
            columns_where=self._columns_where_restriction_id(restriction_id),
            is_active=new_is_active
        )

    async def update_until_date(self, restriction_id: str, new_until_date: Timestamp | None) -> ResultDatabaseRequest:
        return await self.update(
            columns_where=self._columns_where_restriction_id(restriction_id),
            until_date=new_until_date
        )

    async def delete_restriction(self, restriction_id: str) -> ResultDatabaseRequest:
        return await self.delete(id=restriction_id)


    async def delete_expired(self) -> ResultDatabaseRequest:
        reason_forgive: str = 'Истекло'
        now_timestamp: float = datetime_now().timestamp()

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    UPDATE restrictions
                    SET reason_forgive = ?, is_active = FALSE
                    WHERE is_active = TRUE AND until_date IS NOT NULL AND until_date <= ?
                    """,
                    (reason_forgive, now_timestamp)
                )
                await self._conn.commit()
                return ResultDatabaseRequest(success=True, rowcount=cur.rowcount)

        except Exception:
            await self._conn.rollback()
            return INTERNAL_SERVER_ERROR

    async def sync_activity(self) -> ResultDatabaseRequest:
        """
        Наказание активно тогда и только тогда, когда причина прощения не указана.
        """
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    UPDATE restrictions
                    SET is_active = TRUE
                    WHERE is_active = FALSE AND reason_forgive IS NULL;
                    """
                )
                activated: int = cur.rowcount

                await cur.execute(
                    """
                    UPDATE restrictions
                    SET is_active = FALSE
                    WHERE is_active = TRUE AND reason_forgive IS NOT NULL;
                    """
                )
                deactivated: int = cur.rowcount

                await self._conn.commit()
                return ResultDatabaseRequest(success=True, rowcount=activated  + deactivated)

        except Exception:
            await self._conn.rollback()
            return INTERNAL_SERVER_ERROR