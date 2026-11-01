from __future__ import annotations
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from aiosqlite import Connection
    from libapitelethon.types import UserId
    from typedefs import Timestamp
    from constants.enums import RestrictionType

from aiosqlite import IntegrityError

from config import RESTRICTIONS_ID_NBYTES
from utils import datetime_now, token_urlsafe
from dtos import ResultDatabaseRequest
from constants.database import INTERNAL_SERVER_ERROR, INTEGRITY_ERROR, NOT_FOUND


class _TableRestrictions:
    def __init__(self, conn: Connection) -> None:
        self._conn=conn

    async def create(
        self,
        user_id: UserId,
        admin_id: UserId,
        type_str: RestrictionType,
        reason: str,
        until_date: Timestamp | None
    ) -> ResultDatabaseRequest:
        restriction_id = token_urlsafe(RESTRICTIONS_ID_NBYTES)
        type_str: str = type_str.value.upper()
        register_date: Timestamp = datetime_now().timestamp()

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    '''
                    INSERT INTO restrictions (id, user_id, admin_id, "type", reason, until_date, register_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''',
                    (restriction_id, user_id, admin_id, type_str, reason, until_date, register_date)
                )

            await self._conn.commit()
            return ResultDatabaseRequest(success=True)

        except IntegrityError:
            await self._conn.rollback()
            return INTEGRITY_ERROR
        except Exception:
            await self._conn.rollback()
            return INTERNAL_SERVER_ERROR


    async def read(self, restriction_id: str) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'SELECT * FROM restrictions WHERE id = ?',
                    (restriction_id,)
                )

                restriction = await cur.fetchone()
                if restriction is None: return NOT_FOUND

                return ResultDatabaseRequest(success=True, obj=restriction)

        except Exception:
            return INTERNAL_SERVER_ERROR

    async def readall_by_user_id(self, user_id: UserId, active_status: Literal['any', 'active', 'inactive'] = 'any') -> list[ResultDatabaseRequest]:
        sql: str = 'SELECT * FROM restrictions WHERE user_id = ?'

        if active_status != 'any':
            sql += ' AND is_active = '
            if active_status == 'active': sql += 'TRUE'
            elif active_status == 'inactive': sql += 'FALSE'

        async with self._conn.cursor() as cur:
            await cur.execute(
                sql,
                (user_id,)
            )

            restrictions = await cur.fetchall()

            return [ResultDatabaseRequest(success=True, obj=restriction) for restriction in restrictions]


    async def update_reason(self, restriction_id: str, new_reason: str) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'UPDATE restrictions SET reason = ? WHERE id = ? RETURNING id',
                    (new_reason, restriction_id)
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

    async def update_reason_forgive(self, restriction_id: str, new_reason_forgive: str) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'UPDATE restrictions SET reason_forgive = ? WHERE id = ? RETURNING id',
                    (new_reason_forgive, restriction_id)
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

    async def update_is_active(self, restriction_id: str, new_is_active: bool) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'UPDATE restrictions SET is_active = ? WHERE id = ? RETURNING id',
                    (new_is_active, restriction_id)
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

    async def update_until_date(self, restriction_id: str, new_until_date: Timestamp | None) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'UPDATE restrictions SET until_date = ? WHERE id = ? RETURNING id',
                    (new_until_date, restriction_id)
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


    async def delete(self, restriction_id: str) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'DELETE FROM restrictions WHERE id = ? RETURNING id',
                    (restriction_id,)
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


    async def deactivate(self, restriction_id: str, reason_forgive: str) -> ResultDatabaseRequest:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    'UPDATE restrictions SET reason_forgive = ?, is_active = FALSE WHERE id = ? RETURNING id',
                    (reason_forgive, restriction_id)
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

    async def delete_expired(self) -> ResultDatabaseRequest:
        now_timestamp = datetime_now().timestamp()

        async with self._conn.cursor() as cur:
            await cur.execute(
                """
                UPDATE restrictions
                SET is_active = FALSE, reason_forgive = 'Истекло'
                WHERE is_active = TRUE AND until_date IS NOT NULL AND until_date <= ?
                """,
                (now_timestamp,)
            )
            await self._conn.commit()
            return ResultDatabaseRequest(success=True, rowcount=cur.rowcount)

    async def sync_activity(self) -> ResultDatabaseRequest:
        """
        Наказание активно тогда и только тогда, когда причина прощения не указана.
        """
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