from __future__ import annotations
from typing import TYPE_CHECKING#, TypedDict
from datetime import datetime

if TYPE_CHECKING:
    from aiosqlite import Connection
    from aiogram.types import ChatIdUnion

from aiosqlite import connect as aiosqlite_connect
from aiosqlite import Row
from aiogram.types import User

from config import DEFAULT_TZ
from custom_types import BoostyUser, Restriction
from custom_annotations import ChatId#, ChatUsername
import custom_logging as logs


# class _User(TypedDict):
#     id: ChatId
#     first_name: str
#     last_name: str | None = None
#     username: ChatUsername | None = None
#
# class _BoostyUser(TypedDict):
#     user_id: ChatId
#     is_active: int = 1
#     date_register: float
#
# class _Restriction(TypedDict):
#     user_id: ChatId
#     admin_id: ChatId
#     reason: str | None
#     until_date: float | None
#     date_register: float


class DbQuery:
    def __init__(self) -> None:
        self.conn: Connection = None

    async def connect(self) -> None:
        self.conn = await aiosqlite_connect('src/database/oerChatBot.database.sqlite3')
        self.conn.row_factory = Row

        async with self.conn.cursor() as cursor:
            with open('src/database/oerChatBot.schema.sql', encoding='utf-8') as file:
                sql_script = file.read()
            await cursor.executescript(sql_script)
            await self.conn.commit()

    #######################
    #   Таблица 'users'   #
    #######################

    @staticmethod
    def _users_is_bot(user: dict[str]) -> dict[str]:
        user['is_bot'] = 0
        return user

    async def users_create_update(self, user: User) -> bool:
        try:
            async with self.conn.cursor() as cur:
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
                    await self.conn.rollback()
                    logs.record(f'Failed users_create_read_update(): {user}')
                    return False

                await self.conn.commit()
                return True

        except Exception as e:
            await self.conn.rollback()
            logs.record(f'Failed users_create_read_update(): user = {user}, error = {e}')
            return False

    async def users_read(self, user_id: ChatIdUnion) -> User | None:
        query: str = ''
        parameters: tuple = ()

        if isinstance(user_id, ChatId) or user_id.isdigit():
            query = """SELECT * FROM users WHERE id = ?"""
            parameters = (int(user_id),)
        else:
            query = """SELECT * FROM users WHERE username = ?"""
            parameters = (user_id,)

        try:
            async with self.conn.cursor() as cur:
                await cur.execute(query, parameters)

                user = await cur.fetchone()
                if user is None:
                    logs.record(f'Failed users_read(): user_id = {user_id}')
                    return None

                return User(**self._users_is_bot(dict(user)))

        except Exception as e:
            logs.record(f'Failed users_read(): user_id = {user_id}, error = {e}')
            return None

    #############################
    #   Таблица 'boosty_users'  #
    #############################

    async def boosty_create_read(self, user: User) -> BoostyUser | None:
        date_register = datetime.now(DEFAULT_TZ)

        try:
            if not await self.users_create_update(user):
                return None

            async with self.conn.cursor() as cur:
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
                    await cur.execute(
                        """
                        SELECT is_active
                        FROM boosty_users
                        WHERE user_id = ?
                        """,
                        (user.id,)
                    )
                    boosty_user = await cur.fetchone()
                    if boosty_user is None:
                        logs.record(f'Failed boosty_create_read(): user = {user}')
                        return None

                await self.conn.commit()
                return BoostyUser(
                    user=user,
                    is_active=boosty_user[0],
                    date_register=date_register
                )

        except Exception as e:
            await self.conn.rollback()
            logs.record(f'Failed boosty_create_read: user = {user}, error = {e}', prefix='priority')
            return None

    async def boosty_is_active(self, user_id: ChatId) -> bool | None:
        try:
            async with self.conn.cursor() as cur:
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
                    logs.record(f'Failed boosty_is_active(): user_id = {user_id}')
                    return None

                return bool(is_active[0])

        except Exception as e:
            logs.record(f'Failed boosty_is_active(): user_id = {user_id}, error = {e}')
            return False

    async def boosty_update_is_active(self, user_id: ChatId, new_is_active: bool) -> None:
        try:
            async with self.conn.cursor() as cur:
                await cur.execute(
                    """
                    UPDATE boosty_users
                    SET is_active = ?
                    WHERE user_id = ?
                    """,
                    (int(new_is_active), user_id,)
                )

                await self.conn.commit()

        except Exception as e:
            await self.conn.rollback()
            logs.record(f'Failed boosty_update_is_active(): user_id = {user_id}, error = {e}', prefix='priority')

    #############################
    #   Таблица 'restrictions'  #
    #############################

    async def restrictions_create(
        self,
        user: User,
        admin: User,
        reason: str | None,
        date_until: datetime | None
    ) -> Restriction | None:
        date_register = datetime.now(DEFAULT_TZ)
        date_until_timestamp = date_until.timestamp() if date_until else None

        try:
            recorded_user = await self.users_create_update(user)
            recorded_admin = await self.users_create_update(admin)
            if None in (recorded_user, recorded_admin):
                logs.record(f'Failed restrictions_create() #1: user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}')
                return None

            async with self.conn.cursor() as cur:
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
                    await self.conn.rollback()
                    logs.record(f'Failed restrictions_create() #2: user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}')
                    return None

                await self.conn.commit()
                return Restriction(
                    user=user,
                    admin=admin,
                    reason=reason,
                    date_until=date_until,
                    date_register=date_register
                )

        except Exception as e:
            await self.conn.rollback()
            logs.record(f'Failed restrictions_create(): user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}, error = {e}')
            return None

    async def restrictions_read(self, user_id: ChatId) -> Restriction | None:
        try:
            async with self.conn.cursor() as cur:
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
                    logs.record(f'Failed restrictions_read() #1: user_id = {user_id}')
                    return None

                user = await self.users_read(user_id)
                admin = await self.users_read(restriction[0])
                if None in (user, admin):
                    logs.record(f'Failed restrictions_read() #2: user_id = {user_id}')
                    return None

                return Restriction(
                    user=user,
                    admin=admin,
                    reason=restriction[1],
                    date_until=restriction[2],
                    date_register=restriction[3]
                )

        except Exception as e:
            logs.record(f'Failed restrictions_read(): user_id = {user_id}, error = {e}')
            return None

    async def restrictions_delete_expired(self) -> int:
        now_timestamp = datetime.now(DEFAULT_TZ).timestamp()

        async with self.conn.cursor() as cur:
            await cur.execute(
                """
                DELETE FROM restrictions
                WHERE date_until IS NOT NULL AND date_until <= ?
                """,
                (now_timestamp,)
            )
            await self.conn.commit()
            return cur.rowcount


db = DbQuery()