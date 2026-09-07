from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime

if TYPE_CHECKING:
    from aiosqlite import Connection
    from aiogram.types import ChatIdUnion

from aiosqlite import connect as aiosqlite_connect
from aiosqlite import Row
from aiogram.types import User

from ..models import BoostyUser, Restriction
from ..typedefs import ChatId
from ..utils import datetime_now
from .. import log


class TableUsers:
    def __init__(self, conn: Connection) -> None:
        self._conn=conn

    @staticmethod
    def _is_bot(user: dict[str]) -> dict[str]:
        user['is_bot'] = 0
        return user

    async def create_update(self, user: User) -> bool:
        try:
            async with self._conn.cursor() as cur:
                if user.username:
                    await cur.execute(
                        """
                        UPDATE users
                        SET username = NULL
                        WHERE username = ? and id != ?
                        """,
                        (user.username, user.id)
                    )

                await cur.execute(
                    """
                    INSERT INTO users (id, first_name, last_name, username)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        first_name = EXCLUDED.first_name,
                        last_name = EXCLUDED.last_name,
                        username = EXCLUDED.username
                    RETURNING *
                    """,
                    (user.id, user.first_name, user.last_name, user.username)
                )

                recorded_user = await cur.fetchone()
                if recorded_user is None:
                    await self._conn.rollback()
                    log.record(f'Failed users_create_read_update(): {user}')
                    return False

                await self._conn.commit()
                return True

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed users_create_read_update(): user = {user}, error = {e}')
            return False

    async def read(self, user_id: ChatIdUnion) -> User | None:
        query: str = ''
        parameters: tuple = ()

        if isinstance(user_id, ChatId) or user_id.isdigit():
            query = """SELECT * FROM users WHERE id = ?"""
            parameters = (int(user_id),)
        else:
            query = """SELECT * FROM users WHERE username = ?"""
            parameters = (user_id,)

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(query, parameters)

                user = await cur.fetchone()
                if user is None:
                    log.record(f'Failed users_read(): user_id = {user_id}')
                    return None

                return User(**self._is_bot(dict(user)))

        except Exception as e:
            log.record(f'Failed users_read(): user_id = {user_id}, error = {e}')
            return None

class TableBoostyUsers:
    def __init__(self, conn: Connection, users: TableUsers) -> None:
        self._conn=conn
        self._users=users

    async def create_read(self, user: User) -> BoostyUser | None:
        date_register = datetime_now()

        try:
            if not await self._users.create_update(user):
                return None

            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO boosty_users (user_id, date_register)
                    VALUES (?, ?)
                    ON CONFLICT (user_id) DO UPDATE SET user_id = EXCLUDED.user_id
                    RETURNING is_active
                    """,
                    (user.id, date_register.timestamp())
                )

                boosty_user = await cur.fetchone()
                if boosty_user is None:
                    log.record(f'Failed boosty_create_read(): user = {user}, date_register = {date_register}')
                    return None

                await self._conn.commit()
                return BoostyUser(
                    user=user,
                    is_active=boosty_user[0],
                    date_register=date_register
                )

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed boosty_create_read: user = {user}, error = {e}', prefix='priority')
            return None

    async def is_active(self, user_id: ChatId) -> bool | None:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    SELECT is_active
                    FROM boosty_users
                    WHERE user_id = ?
                    """,
                    (user_id,)
                )

                is_active = await cur.fetchone()
                if is_active is None:
                    log.record(f'Failed boosty_is_active(): user_id = {user_id}')
                    return None

                return bool(is_active[0])

        except Exception as e:
            log.record(f'Failed boosty_is_active(): user_id = {user_id}, error = {e}')
            return False

    async def update_is_active(self, user_id: ChatId, new_is_active: bool) -> None:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    UPDATE boosty_users
                    SET is_active = ?
                    WHERE user_id = ?
                    """,
                    (int(new_is_active), user_id,)
                )

                await self._conn.commit()

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed boosty_update_is_active(): user_id = {user_id}, error = {e}', prefix='priority')

class TableRestrictions:
    def __init__(self, conn: Connection, users: TableUsers):
        self._conn=conn
        self._users=users

    async def create(
        self,
        user: User,
        admin: User,
        reason: str | None,
        date_until: datetime | None
    ) -> Restriction | None:
        date_register = datetime_now()
        date_until_timestamp = date_until.timestamp() if date_until else None

        try:
            recorded_user = await self._users.create_update(user)
            recorded_admin = await self._users.create_update(admin)
            if None in (recorded_user, recorded_admin):
                log.record(f'Failed restrictions_create() #1: user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}')
                return None

            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO restrictions (user_id, admin_id, reason, date_until, date_register)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT (user_id) DO UPDATE SET user_id = EXCLUDED.user_id
                    RETURNING reason
                    """,
                    (user.id, admin.id, reason, date_until_timestamp, date_register.timestamp())
                )

                restricted_user = await cur.fetchone()
                if restricted_user is None:
                    await self._conn.rollback()
                    log.record(f'Failed restrictions_create() #2: user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}')
                    return None

                await self._conn.commit()
                return Restriction(
                    user=user,
                    admin=admin,
                    reason=reason,
                    date_until=date_until,
                    date_register=date_register
                )

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed restrictions_create(): user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}, error = {e}')
            return None

    async def read(self, user_id: ChatId) -> Restriction | None:
        try:
            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    SELECT admin_id, reason, date_until, date_register
                    FROM restrictions
                    WHERE user_id = ?
                    """,
                    (user_id,)
                )

                restriction = await cur.fetchone()
                if restriction is None:
                    log.record(f'Failed restrictions_read() #1: user_id = {user_id}')
                    return None

                user = await self._users.read(user_id)
                admin = await self._users.read(restriction[0])
                if None in (user, admin):
                    log.record(f'Failed restrictions_read() #2: user_id = {user_id}')
                    return None

                return Restriction(
                    user=user,
                    admin=admin,
                    reason=restriction[1],
                    date_until=restriction[2],
                    date_register=restriction[3]
                )

        except Exception as e:
            log.record(f'Failed restrictions_read(): user_id = {user_id}, error = {e}')
            return None

    async def delete_expired(self) -> int:
        now_timestamp = datetime_now().timestamp()

        async with self._conn.cursor() as cur:
            await cur.execute(
                """
                DELETE FROM restrictions
                WHERE date_until IS NOT NULL AND date_until <= ?
                """,
                (now_timestamp,)
            )
            await self._conn.commit()
            return cur.rowcount

class Database:
    def __init__(self, conn: Connection) -> None:
        self.conn=conn
        self.users=TableUsers(conn)
        self.boosty_users=TableBoostyUsers(conn, self.users)
        self.restrictions=TableRestrictions(conn, self.users)

    @classmethod
    async def connect(cls) -> Database:
        conn = await aiosqlite_connect('src/database/oerChatBot.database.sqlite3')
        conn.row_factory = Row

        async with conn.cursor() as cursor:
            with open('src/database/oerChatBot.schema.sql', encoding='utf-8') as file:
                sql_script = file.read()
            await cursor.executescript(sql_script)
            await conn.commit()

        return cls(conn)

    async def close_connection(self) -> None:
        await self.conn.close()
