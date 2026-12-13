from __future__ import annotations
from asyncio import run

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from libapitelethon.integrations.aiogram import ApiTelethonAiogram
from libapidokuwiki import DokuWikiClient
from dishka.integrations.aiogram import setup_dishka

from config import (
    AIOGRAM_TOKEN,
    LIBAPITELETHON_PROTOCOL, LIBAPITELETHON_URL,
    LIBAPIDOKUWIKI_URL, LIBAPIDOKUWIKI_TOKEN,
    DEFAULT_TIMEOUT, DEFAULT_PROXY_URL
)
from di import set_container
from bot import routers


async def main() -> None:
    bot: Bot = Bot(
        token=AIOGRAM_TOKEN,
        session=AiohttpSession(
            proxy=DEFAULT_PROXY_URL
        ),
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
            link_preview_is_disabled=True
        )
    )
    dispatcher: Dispatcher = Dispatcher(
        name='ourempirenewsbot'
    )
    libapitelethon: ApiTelethonAiogram = ApiTelethonAiogram(
        protocol=LIBAPITELETHON_PROTOCOL,
        url=LIBAPITELETHON_URL
    )
    libapidokuwiki: DokuWikiClient = DokuWikiClient(
        url=LIBAPIDOKUWIKI_URL,
        token=LIBAPIDOKUWIKI_TOKEN,
        timeout=DEFAULT_TIMEOUT.total, # type: ignore[reportArgumentType] # total не может быть None, так в config.py всегда подставляется значение по умолчанию
        proxy_url=DEFAULT_PROXY_URL
    )

    dispatcher.include_routers(*routers)

    container = set_container(
        bot=bot,
        dispatcher=dispatcher,
        libapitelethon=libapitelethon,
        libapidokuwiki=libapidokuwiki
    )
    setup_dishka(
        container=container,
        router=dispatcher,
        auto_inject=True
    )

    print(1)
    try:
        await bot.delete_webhook(
            drop_pending_updates=True,
            request_timeout=10
        )
        await dispatcher.start_polling(bot) # type: ignore[reportUnknownMemberType] # Мне не ясна причина жалобы pylance (FIXME ??)
    finally:
        await container.close()
        await bot.session.close()

if __name__ == '__main__':
    run(main())