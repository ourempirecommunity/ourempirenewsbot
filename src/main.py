from asyncio import run

from aiogram import Dispatcher

from config import bot
from database import db
from custom_types.dokuwiki import dw

import custom_logging as logs

from bot.handlers_and_callbacks import rt as hcrt
from bot.events import rt as ert
import schedulers

dp = Dispatcher()


async def main() -> None:
    print('Starting')
    try:
        logs.startup()

        await db.connect()
        print('Database connected')

        await dw.connect()
        print('DokuWiki connected')

        dp.include_router(hcrt)
        dp.include_router(ert)
        await bot.delete_webhook(drop_pending_updates=True)
        print('Telegram connected')

        schedulers.cleanup_expired_restrictions.start()
        print('Schedulers started')

        print('Fully started')
        await dp.start_polling(bot)

    finally:
        await bot.session.close()

if __name__ == '__main__':
    run(main())