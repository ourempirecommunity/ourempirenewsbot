from __future__ import annotations
from asyncio import run

from aiogram import Dispatcher
from libretranslatepy import LibreTranslateAPI

from .config import (
    bot,
    DOKUWIKI_URL, DOKUWIKI_TOKEN,
    LIBRETRANSLATE_URL
)
from .bot.handlers_and_callbacks import rt as hcrt
from .bot.events import rt as ert
from .database.db_query import Database
from .dokuwiki.dokuwiki import DokuWikiAPI
from . import singleton
from . import schedulers
from . import log

dp = Dispatcher()


def start_logging() -> None:
    log.start()
    print('Logging started')

async def start_singleton() -> None:
    db = await Database.connect()
    singleton.set_db(db)
    print('Database connected')

    dw = DokuWikiAPI(DOKUWIKI_URL, DOKUWIKI_TOKEN)
    await dw.connect()
    singleton.set_dw(dw)
    print('DokuWiki connected')

    lt = LibreTranslateAPI(LIBRETRANSLATE_URL)
    lt.translate('Hello, World!', timeout=10)
    singleton.set_lt(lt)
    print('LibreTranslate connected')

def start_schedulers() -> None:
    schedulers.cleanup_expired_restrictions.start()
    schedulers.activate_null_reason_forgive_restrictions.start()
    print('Schedulers started')

def include_routers(dp: Dispatcher) -> None:
    dp.include_router(hcrt)
    dp.include_router(ert)
    print('Routers included')


async def main() -> None:
    try:
        print('Starting')

        start_logging()
        await start_singleton()
        include_routers(dp)

        await bot.delete_webhook(
            drop_pending_updates=True,
            request_timeout=10
        ); print('Telegram connected')

        start_schedulers()

        print('Fully started')
        await dp.start_polling(bot)

    except KeyboardInterrupt:
        schedulers.cleanup_expired_restrictions.shutdown()
        await singleton.get_db().close_connection()
        await bot.session.close()

if __name__ == '__main__':
    run(main())
