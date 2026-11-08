from __future__ import annotations
from collections.abc import AsyncGenerator

from dishka import Provider, Scope, provide
from aiosqlite import (
    connect as aiosqlite_connect,
    Row,
    Connection
)
from libapitelethon.integrations.aiogram import ApiTelethonAiogram
from aiogram import Bot, Dispatcher

from config import PATH_DATABASE_SCHEMA, PATH_DATABASE_FILE
from repositories import RepositoryBoostyUsers, RepositoryRestrictions
from services.restrictions import ServiceRestrictions


class ProviderExternal(Provider):
    scope = Scope.APP

    def __init__(
        self,
        bot: Bot,
        dispatcher: Dispatcher,
        api_telethon: ApiTelethonAiogram,
    ) -> None:
        super().__init__()
        self._bot = bot
        self._dispatcher = dispatcher
        self._api_telethon = api_telethon

    @provide
    def bot(self) -> Bot:
        return self._bot

    @provide
    def dispatcher(self) -> Dispatcher:
        return self._dispatcher

    @provide
    def api_telethon(self) -> ApiTelethonAiogram:
        return self._api_telethon

class ProviderDatabase(Provider):
    scope = Scope.APP

    @provide
    async def connection(self) -> AsyncGenerator[Connection, None]:
        conn = await aiosqlite_connect(PATH_DATABASE_FILE)
        conn.row_factory = Row

        try:
            async with conn.cursor() as cur:
                await cur.executescript(PATH_DATABASE_SCHEMA.read_text())
            await conn.commit()
            yield conn
        finally:
            await conn.close()


class ProviderRepositories(Provider):
    scope = Scope.APP

    @provide
    def restrictions(self, conn: Connection) -> RepositoryRestrictions:
        return RepositoryRestrictions(conn)

    @provide
    def boosty_users(self, conn: Connection) -> RepositoryBoostyUsers:
        return RepositoryBoostyUsers(conn)


class ProviderServices(Provider):
    scope = Scope.APP

    @provide
    def restrictions_service(
        self,
        repository: RepositoryRestrictions,
        api_telethon: ApiTelethonAiogram
    ) -> ServiceRestrictions:
        return ServiceRestrictions(
            repository=repository,
            api_telethon=api_telethon
        )