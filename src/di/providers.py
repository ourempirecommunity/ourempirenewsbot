from __future__ import annotations
from collections.abc import AsyncGenerator

from dishka import Provider, Scope, provide # type: ignore[reportUnknownVariableType] # Мне не ясна причина жалобы pylance (FIXME ??)
from aiosqlite import (
    connect as aiosqlite_connect,
    Row,
    Connection
)
from libapitelethon.integrations.aiogram import ApiTelethonAiogram
from libapidokuwiki import DokuWikiClient
from aiogram import Bot, Dispatcher

from config import DATABASE_PATH_FILE, DATABASE_PATH_SCHEMA
from repositories import (
    RepositoryBoostyUsers,
    RepositoryRestrictions,
    RepositoryAppeals, RepositoryAppealsMessages
)
from dtos import AppealRichFactory
from services import ServiceRestrictions, ServiceAppeals


class ProviderExternal(Provider):
    scope = Scope.APP

    def __init__(
        self,
        bot: Bot,
        dispatcher: Dispatcher,
        libapitelethon: ApiTelethonAiogram,
        libapidokuwiki: DokuWikiClient
    ) -> None:
        super().__init__()
        self._bot = bot
        self._dispatcher = dispatcher
        self._libapitelethon = libapitelethon
        self._libapidokuwiki = libapidokuwiki

    @provide
    def bot(self) -> Bot:
        return self._bot

    @provide
    def dispatcher(self) -> Dispatcher:
        return self._dispatcher

    @provide
    def libapitelethon(self) -> ApiTelethonAiogram:
        return self._libapitelethon

    @provide
    def libapidokuwiki(self) -> DokuWikiClient:
        return self._libapidokuwiki

class ProviderDatabase(Provider):
    scope = Scope.APP

    @provide
    async def connection(self) -> AsyncGenerator[Connection, None]:
        conn = await aiosqlite_connect(DATABASE_PATH_FILE)
        conn.row_factory = Row

        try:
            async with conn.cursor() as cur:
                await cur.executescript(DATABASE_PATH_SCHEMA.read_text())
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

    @provide
    def appeals(self, conn: Connection) -> RepositoryAppeals:
        return RepositoryAppeals(conn)

    @provide
    def appeals_messages(self, conn: Connection) -> RepositoryAppealsMessages:
        return RepositoryAppealsMessages(conn)

class ProviderFactories(Provider):
    scope = Scope.APP

    @provide
    def appeal_rich_factory(
        self,
        tl: ApiTelethonAiogram,
        appeals_messages: RepositoryAppealsMessages,
        restrictions: RepositoryRestrictions,
    ) -> AppealRichFactory:
        return AppealRichFactory(tl, appeals_messages, restrictions)

class ProviderServices(Provider):
    scope = Scope.APP

    @provide
    def service_restrictions(self, repository: RepositoryRestrictions) -> ServiceRestrictions:
        return ServiceRestrictions(repository)

    @provide
    def service_appeals(
        self,
        repository: RepositoryAppeals,
        repository_messages: RepositoryAppealsMessages,
        appeal_rich_factory: AppealRichFactory,
        bot: Bot
    ) -> ServiceAppeals:
        return ServiceAppeals(repository, repository_messages, appeal_rich_factory, bot)