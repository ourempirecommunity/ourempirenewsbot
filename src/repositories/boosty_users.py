from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from libapitelethon.types import UserId
    from typedefs import Timestamp

from utils import datetime_now
from dtos import ResultDatabaseRequest
from database.repositories.base import RepositoryBase


class RepositoryBoostyUsers(RepositoryBase):
    _table_name = 'boosty_users'

    async def create(self, user_id: UserId) -> ResultDatabaseRequest:
        register_date: Timestamp = datetime_now().timestamp()

        result = await self.insert(
            columns_returning=['register_date'],
            user_id=user_id,
            register_date=register_date
        )
        return result[0]

    async def update_is_active(self, user_id: UserId, new_is_active: bool) -> ResultDatabaseRequest:
        return await self.update(
            columns_where={'user_id': user_id},
            is_active=new_is_active
        )

    async def delete_user(self, user_id: UserId) -> ResultDatabaseRequest:
        return await self.delete(user_id=user_id)