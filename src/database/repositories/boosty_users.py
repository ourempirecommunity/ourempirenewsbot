from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from libapitelethon.types import UserId
    from typedefs import Timestamp

from aiosqlite import IntegrityError

from utils import datetime_now
from dtos import ResultDatabaseRequest
from database.repositories.base import RepositoryBase
from constants.database import INTERNAL_SERVER_ERROR, INTEGRITY_ERROR, NOT_FOUND


class RepositoryBoostyUsers(RepositoryBase):
    _table_name = 'boosty_users'

    async def create(self, user_id: UserId) -> ResultDatabaseRequest:
        register_date: Timestamp = datetime_now().timestamp()

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'INSERT INTO boosty_users (user_id, register_date) VALUES (?, ?)',
                    (user_id, register_date)
                )

            await self._conn.commit()
            return ResultDatabaseRequest(success=True)

        except IntegrityError:
            await self._conn.rollback()
            return INTEGRITY_ERROR
        except Exception:
            await self._conn.rollback()
            return INTERNAL_SERVER_ERROR

    async def update_is_active(self, user_id: UserId, new_is_active: bool) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'UPDATE boosty_users SET is_active = ? WHERE user_id = ? RETURNING user_id',
                    (new_is_active, user_id)
                )

                result = await cur.fetchone()
                if result is None:
                    await self._conn.rollback()
                    return NOT_FOUND

                await self._conn.commit()
                return ResultDatabaseRequest(success=True)

        except Exception:
            await self._conn.rollback()
            return INTERNAL_SERVER_ERROR

    async def delete(self, user_id: UserId) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'DELETE FROM boosty_users WHERE user_id = ? RETURNING user_id',
                    (user_id,)
                )

                result = await cur.fetchone()
                if result is None:
                    await self._conn.rollback()
                    return NOT_FOUND

                await self._conn.commit()
                return ResultDatabaseRequest(success=True)

        except Exception:
            await self._conn.rollback()
            return INTERNAL_SERVER_ERROR