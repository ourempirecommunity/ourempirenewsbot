from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from dishka import AsyncContainer
    from libapitelethon.integrations.aiogram import ApiTelethonAiogram
    from aiogram import Bot, Dispatcher

from dishka import make_async_container
from dishka.integrations.aiogram import AiogramProvider

from .providers import (
    ProviderExternal,
    ProviderDatabase,
    ProviderRepositories,
    ProviderServices
)


def create_container(
    bot: Bot,
    dispatcher: Dispatcher,
    api_telethon: ApiTelethonAiogram,
) -> AsyncContainer:
    return make_async_container(
        ProviderExternal(
            bot=bot,
            dispatcher=dispatcher,
            api_telethon=api_telethon
        ),
        ProviderDatabase(),
        ProviderRepositories(),
        ProviderServices(),
        AiogramProvider()
    )