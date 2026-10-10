from __future__ import annotations
from typing import TYPE_CHECKING
from datetime import datetime
from emoji import is_emoji

if TYPE_CHECKING:
    from aiosqlite import Connection
    from aiogram.types import ChatIdUnion
    from typedefs import RestrictionType, StringError, DictRestriction

from aiosqlite import connect as aiosqlite_connect
from aiosqlite import Row
from aiogram.types import User, Chat

from ..config import REASON_FORGIVE_EXPIRED
from ..typedefs import ChatId
from ..models import BoostyUser, Restriction, FanChat
from ..utils import datetime_now, token_urlsafe, nohtml
from .. import log


class TableUsers:
    def __init__(self, conn: Connection) -> None:
        self._conn=conn

    @staticmethod
    def _is_bot(user: dict[str]) -> dict[str]:
        user['is_bot'] = 0
        return user

    async def create_update(self, user: User) -> bool:
        """
        Записывает данные пользователя. Если данные уже есть, то обновляет их.

        :return True: Запись данных прошла успешно.
        :return False: Произошла ошибка.
        """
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
                    log.record(f'Failed TableUsers.create_update(): {user}')
                    return False

                await self._conn.commit()
                return True

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed TableUsers.create_update(): user = {user}, error = {e}')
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
                    log.record(f'Failed TableUsers.read(): user_id = {user_id}')
                    return None

                return User(**self._is_bot(dict(user)))

        except Exception as e:
            log.record(f'Failed TableUsers.read(): user_id = {user_id}, error = {e}')
            return None

class TableChats:
    def __init__(self, conn: Connection) -> None:
        self._conn=conn

    async def create_update(self, chat: Chat) -> bool:
        """
        Записывает данные чата. Если данные уже есть, то обновляет их.

        :return True: Запись данных прошла успешно.
        :return False: Произошла ошибка.
        """

        try:
            async with self._conn.cursor() as cur:
                if chat.username:
                    await cur.execute(
                        """
                        UPDATE chats
                        SET username = NULL
                        WHERE username = ? and id != ?
                        """,
                        (chat.username, chat.id)
                    )

                await cur.execute(
                    """
                    INSERT INTO chats (id, "type", title, username, first_name, last_name, is_forum)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(id) DO UPDATE SET
                        "type" = EXCLUDED."type",
                        title = EXCLUDED.title,
                        username = EXCLUDED.username,
                        first_name = EXCLUDED.first_name,
                        last_name = EXCLUDED.last_name,
                        is_forum = EXCLUDED.is_forum
                    RETURNING *
                    """,
                    (chat.id, chat.type, chat.title, chat.username, chat.first_name, chat.last_name, chat.is_forum)
                )

                recorded_chat = await cur.fetchone()
                if recorded_chat is None:
                    await self._conn.rollback()
                    log.record(f'Failed TableChats.create_update(): {chat}')
                    return False

                await self._conn.commit()
                return True

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed TableChats.create_update(): chat = {chat}, error = {e}')
            return False

    async def read(self, chat_id: ChatIdUnion) -> Chat | None:
        query: str = ''
        parameters: tuple = ()

        if isinstance(chat_id, ChatId) or chat_id.isdigit():
            query = """SELECT * FROM chats WHERE id = ?"""
            parameters = (int(chat_id),)
        else:
            query = """SELECT * FROM chats WHERE username = ?"""
            parameters = (chat_id,)

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(query, parameters)

                chat = await cur.fetchone()
                if chat is None:
                    log.record(f'Failed TableChats.read(): chat_id = {chat_id}')
                    return None

                return Chat(**dict(chat))

        except Exception as e:
            log.record(f'Failed TableChats.read(): chat_id = {chat_id}, error = {e}')
            return None

class TableBoostyUsers:
    def __init__(self, conn: Connection, users: TableUsers) -> None:
        self._conn=conn
        self._users=users

    async def create_read(self, user: User) -> BoostyUser | None:
        """
        Записывает данные пользователя. Если данные уже есть, то ничего не делает.

        :return BoostyUser: Операция прошла успешно.
        :return None: Произошла ошибка.
        """
        date_register = datetime_now()
        date_register_timestamp = date_register.timestamp()

        try:
            if not await self._users.create_update(user):
                return None

            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO boosty_users (user_id, date_register)
                    VALUES (?, ?)
                    ON CONFLICT (user_id) DO UPDATE SET user_id = EXCLUDED.user_id -- Заглушка
                    RETURNING is_active
                    """,
                    (user.id, date_register_timestamp)
                )

                boosty_user = await cur.fetchone()
                if boosty_user is None:
                    log.record(f'Failed TableBoostyUsers.create_read(): user = {user}, date_register = {date_register}')
                    return None

                await self._conn.commit()
                return BoostyUser(
                    user=user,
                    is_active=boosty_user[0],
                    date_register=date_register
                )

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed TableBoostyUsers.create_read: user = {user}, error = {e}', prefix='priority')
            return None

    async def is_active(self, user_id: ChatId) -> bool | None:
        """
        :return True: У пользователя ЕСТЬ активная подписка на Бусти.
        :return False: У пользователя НЕТ активной подписки на Бусти.
        :return None: Произошла ошибка.
        """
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
                    log.record(f'Failed TableBoostyUsers.is_active(): user_id = {user_id}')
                    return None

                return bool(is_active[0])

        except Exception as e:
            log.record(f'Failed TableBoostyUsers.is_active(): user_id = {user_id}, error = {e}')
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
            log.record(f'Failed TableBoostyUsers.update_is_active(): user_id = {user_id}, error = {e}', prefix='priority')

class TableFanChats:
    def __init__(self, conn: Connection, chats: TableChats) -> None:
        self._conn=conn
        self._chats=chats

    async def _check_data(
        self,
        chat: Chat,
        code_name: str,
        emoji: str
    ) -> None | StringError:
        if not await self._chats.create_update(chat):
            return 'Неудалось записать чат в базу данных'
        if 3 > len(code_name) > 5:
            return 'Длинна кодового названия должна быть 3-5 символа'
        if not is_emoji(emoji):
            return 'Нужно одно эмодзи'

        async with self._conn.cursor() as cur:
            await cur.execute(
                """
                SELECT 1
                FROM fan_chats
                WHERE chat_id != ? AND code_name = ?
                """,
                (chat.id, code_name)
            )
            res = await cur.fetchone()
            if res:
                return 'Чат с таким кодовым названием уже существует'

        return None

    async def create_update(
        self,
        chat: Chat,
        code_name: str,
        emoji: str
    ) -> FanChat | StringError:
        try:
            res = await self._check_data(chat, code_name, emoji)
            if isinstance(res, StringError):
                return res

            async with self._conn.cursor() as cur:
                await cur.execute(
                    """
                    INSERT INTO fan_chats (chat_id, code_name, emoji)
                    VALUES (?, ?, ?)
                    ON CONFLICT (chat_id) DO UPDATE SET emoji = EXCLUDED.emoji  -- Заглушка
                    """,
                    (chat.id, code_name, emoji)
                )

                fan_chat = await cur.fetchone()
                if fan_chat is None:
                    log.record(f'Failed TableFanChats.create_update(): chat = {chat}, code_name = {code_name}, emoji = {emoji}')
                    return 'Непредвиденная ошибка базы данных'

                await self._conn.commit()
                return FanChat(
                    chat=chat,
                    code_name=code_name,
                    emoji=emoji
                )

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed TableFanChats.create_update(): chat = {chat}, code_name = {code_name}, emoji = {emoji}, error = {e}')
            return 'Непредвиденная ошибка базы данных'

    async def read(self, chat_id: ChatId | str) -> FanChat | None:
        query: str = ''
        parameters: tuple = ()

        if isinstance(chat_id, ChatId) or chat_id.isdigit():
            query = """SELECT * FROM fan_chats WHERE chat_id = ?"""
            parameters = (int(chat_id),)
        else:
            query = """SELECT * FROM fan_chats WHERE code_name = ?"""
            parameters = (chat_id,)

        try:
            async with self._conn.cursor() as cur:
                await cur.execute(query, parameters)

                fan_chat = await cur.fetchone()
                if fan_chat is None:
                    log.record(f'Failed TableFanChats.read(): chat_id = {chat_id}')
                    return None

                return FanChat(**dict(fan_chat))

        except Exception as e:
            log.record(f'Failed TableFanChats.read(): chat_id = {chat_id}, error = {e}')
            return None

class TableRestrictions:
    def __init__(self, conn: Connection, users: TableUsers):
        self._conn=conn
        self._users=users

    async def create(
        self,
        user: User,
        admin: User,
        type: RestrictionType,
        reason: str | None,
        date_until: datetime | None
    ) -> Restriction | None:
        id: str = ''
        date_register = datetime_now()
        date_register_timestamp = date_register.timestamp()
        date_until_timestamp = date_until.timestamp() if date_until else None
        if reason: reason = nohtml(reason)

        try:
            recorded_user = await self._users.create_update(user)
            recorded_admin = await self._users.create_update(admin)
            if None in (recorded_user, recorded_admin):
                log.record(f'Failed TableRestrictions.create() #1: user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}')
                return None

            async with self._conn.cursor() as cur:
                while True:
                    id: str = token_urlsafe(4)
                    await cur.execute(
                        """
                        SELECT 1
                        FROM restrictions
                        WHERE id = ?
                        """,
                        (id,)
                    )
                    res = await cur.fetchone()
                    if res is None:
                        break

                await cur.execute(
                    """
                    INSERT INTO restrictions (id, user_id, admin_id, "type", reason, date_until, date_register)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    RETURNING 1
                    """,
                    (id, user.id, admin.id, type, reason, date_until_timestamp, date_register_timestamp)
                )

                restriction = await cur.fetchone()
                if restriction is None:
                    await self._conn.rollback()
                    log.record(f'Failed TableRestrictions.create() #2: user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}')
                    return None

                await self._conn.commit()
                return Restriction(
                    id=id,
                    user=user,
                    admin=admin,
                    type=type,
                    reason=reason,
                    reason_forgive=None,
                    is_active=True,
                    date_until=date_until,
                    date_register=date_register
                )

        except Exception as e:
            await self._conn.rollback()
            log.record(f'Failed TableRestrictions.create(): user = {user}, admin = {admin}, until_date = {date_until}, reason = {reason}, error = {e}')
            return None

    async def readall(
        self,
        user_id: ChatId,
        select_only_active: bool,
        user_is_admin: bool = False,
        type: RestrictionType | None = None
    ) -> list[Restriction] | None:
        try:
            sql: str = 'SELECT * FROM restrictions WHERE '
            parameters: list = [user_id]

            if user_is_admin: sql += 'admin_id'
            else: sql += 'user_id'
            sql += ' = ?'
            if type:
                sql += f' AND "type" = ?'
                parameters.append(type)
            if select_only_active:
                sql += ' AND is_active = TRUE'

            async with self._conn.cursor() as cur:
                async def id_to_obj(restriction_raw: DictRestriction) -> dict | None:
                    restriction_dict: dict = dict(restriction_raw)

                    del restriction_dict['user_id']
                    del restriction_dict['admin_id']

                    restriction_dict['user'] = await self._users.read(restriction_raw['user_id'])
                    restriction_dict['admin'] = await self._users.read(restriction_raw['admin_id'])
                    if None in (restriction_dict['user'], restriction_dict['admin']):
                        log.record(f'Failed TableRestrictions.readall().id_to_obj(): user_id = {restriction_raw["user_id"]}, admin_id = {restriction_raw["admin_id"]}')
                        return None

                    return restriction_dict

                await cur.execute(sql, parameters)

                restrictions_raw: list[DictRestriction] = await cur.fetchall()
                if restrictions_raw is None:
                    log.record(f'Failed TableRestrictions.readall(): user_id = {user_id}')
                    return None

                restrictions: list[Restriction] = []
                for restriction_raw in restrictions_raw:
                    restriction = await id_to_obj(restriction_raw)
                    if restriction is None: return None
                    restrictions.append(Restriction(**restriction))

                return restrictions

        except Exception as e:
            log.record(f'Failed TableRestrictions.readall(): user_id = {user_id}, error = {e}')
            return None

    @staticmethod
    def is_there_active(restrictions: list[Restriction]) -> Restriction | None:
        for restriction in restrictions:
            if restriction.is_active:
                return restriction
        return None

    async def delete_expired(self) -> int:
        now_timestamp = datetime_now().timestamp()

        async with self._conn.cursor() as cur:
            await cur.execute(
                """
                UPDATE restrictions
                SET is_active = FALSE, reason_forgive = ?
                WHERE is_active = TRUE AND date_until IS NOT NULL AND date_until <= ?
                """,
                (REASON_FORGIVE_EXPIRED, now_timestamp)
            )
            await self._conn.commit()
            return cur.rowcount

    async def sync_activity(self) -> int:
        """Наказание активно тогда и только тогда, когда причина прощения не указана"""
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
            return activated + deactivated

class Database:
    def __init__(self, conn: Connection) -> None:
        self.conn=conn
        self.users=TableUsers(conn)
        self.chats=TableChats(conn)
        self.boosty_users=TableBoostyUsers(conn, self.users)
        self.fan_chats=TableFanChats(conn, self.chats)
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
