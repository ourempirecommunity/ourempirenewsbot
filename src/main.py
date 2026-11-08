from __future__ import annotations
from asyncio import run

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from libapitelethon.integrations.aiogram import ApiTelethonAiogram
from dishka.integrations.aiogram import setup_dishka

from config import (
    BOT_TOKEN, PROXY_URL,
    API_TELETHON_PROTOCOL, API_TELETHON_URL
)
from di import create_container
from bot import router_handlers

if PROXY_URL:
    from aiogram.client.session.aiohttp import AiohttpSession


async def main() -> None:
    bot = Bot(
        token=BOT_TOKEN,
        session=None if PROXY_URL is None else AiohttpSession(PROXY_URL),
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
            link_preview_is_disabled=True
        )
    )
    dispatcher = Dispatcher()
    api_telethon: ApiTelethonAiogram = ApiTelethonAiogram(
        protocol=API_TELETHON_PROTOCOL,
        url=API_TELETHON_URL
    )

    container = create_container(
        bot=bot,
        dispatcher=dispatcher,
        api_telethon=api_telethon
    )
    setup_dishka(
        container=container,
        router=dispatcher,
        auto_inject=True
    )

    dispatcher.include_router(router_handlers)

    try:
        await bot.delete_webhook(
            drop_pending_updates=True,
            request_timeout=10
        )
        await dispatcher.start_polling(bot)
    finally:
        await container.close()
        await bot.session.close()

if __name__ == '__main__':
    run(main())