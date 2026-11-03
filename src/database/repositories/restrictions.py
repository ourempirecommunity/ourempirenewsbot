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
        return result[0]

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