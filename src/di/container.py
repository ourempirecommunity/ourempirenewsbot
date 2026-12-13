from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aiogram import Bot, Dispatcher
    from libapitelethon.integrations.aiogram import ApiTelethonAiogram
    from libapidokuwiki import DokuWikiClient
    from dishka import AsyncContainer

from dishka import make_async_container
from dishka.integrations.aiogram import AiogramProvider

from .providers import (
    ProviderExternal,
    ProviderDatabase,
    ProviderRepositories,
    ProviderFactories,
    ProviderServices
)


_container: AsyncContainer | None = None


def set_container(
    bot: Bot,
    dispatcher: Dispatcher,
    libapitelethon: ApiTelethonAiogram,
    libapidokuwiki: DokuWikiClient
) -> AsyncContainer:
    return make_async_container(
        ProviderExternal(
            bot=bot,
            dispatcher=dispatcher,
            libapitelethon=libapitelethon,
            libapidokuwiki=libapidokuwiki
        ),
        ProviderDatabase(),
        ProviderRepositories(),
        ProviderFactories(),
        ProviderServices(),
        AiogramProvider()
    )

def get_container() -> AsyncContainer:
    global _container
    if _container is None:
        raise RuntimeError('Container is not initialized')
    return _container