from __future__ import annotations
from asyncio import run

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from libapitelethon.integrations.aiogram.client import ApiTelethonAiogram

from config import BOT_TOKEN, PROXY_URL
from bot import router_handlers
from database import Database
from singleton import set_bot, set_th, set_db

if PROXY_URL:
    from aiogram.client.session.aiohttp import AiohttpSession


DP = Dispatcher()


def init_bot() -> Bot:
    session = None
    if PROXY_URL:
        session = AiohttpSession(proxy=PROXY_URL)

    default = DefaultBotProperties(
        parse_mode=ParseMode.HTML,
        link_preview_is_disabled=True
    )

    bot = Bot(
        token=BOT_TOKEN,
        session=session,
        default=default
    )

    set_bot(bot)
    return bot

def init_api_telethon() -> ApiTelethonAiogram:
    th = ApiTelethonAiogram()
    set_th(th)
    return th

async def init_database() -> Database:
    db = await Database.connect()
    set_db(db)
    return db


async def main() -> None:
    bot = init_bot()
    init_api_telethon()
    db = await init_database()

    DP.include_router(router_handlers)

    await bot.delete_webhook(
        drop_pending_updates=True,
        request_timeout=10
    )

    try:
        print('OK, let\'s go')
        await DP.start_polling(bot)
    finally:
        await bot.session.close()
        await db.close()

if __name__ == '__main__':
    run(main())