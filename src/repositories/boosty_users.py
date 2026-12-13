from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    from typedefs import UserId

from utils import datetime_now
from .base import RepositoryBase
from models import BoostyUser
from errors import DatabaseBaseError


@dataclass(frozen=True)
class RepositoryBoostyUsers(RepositoryBase[BoostyUser]):
    _table_name = 'boosty_users'
    _model = BoostyUser

    async def create(self, user_id: UserId) -> bool:
        register_date = datetime_now().timestamp()

        try:
            result = await self.insert(
                do_returning=False,
                user_id=user_id,
                register_date=register_date
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def update_is_active(self, user_id: UserId, new_is_active: bool) -> bool:
        try:
            result = await self.update(
                {'user_id': user_id},
                is_active=new_is_active,
                do_returning=False
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)

    async def delete_user(self, user_id: UserId) -> bool:
        try:
            result = await self.delete(
                do_returning=False,
                user_id=user_id
            )
        except DatabaseBaseError:
            raise
        else:
            return bool(result)