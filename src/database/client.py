from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aiosqlite import Connection

from aiosqlite import (
    connect as aiosqlite_connect,
    Row
)

from database.tables import _TableBoostyUsers, _TableRestrictions


class Database:
    def __init__(self, conn: Connection) -> None:
        self.conn=conn
        self.boosty_users=_TableBoostyUsers(conn)
        self.restrictions=_TableRestrictions(conn)

    @classmethod
    async def connect(cls) -> Database:
        conn = await aiosqlite_connect('db.db')
        conn.row_factory = Row

        async with conn.cursor() as cur:
            with open('src/database/schema.sql') as file:
                sql_script = file.read()

            await cur.executescript(sql_script)

            return cls(conn)

    async def close(self) -> None:
        await self.conn.close()