from apscheduler.schedulers.asyncio import AsyncIOScheduler

import custom_logging as logs
from database import db


async def restrictions_cleanup_expired() -> None:
    try:
        deleted_count = await db.restrictions_delete_expired()
        if deleted_count > 0:
            logs.record(f'schedulers: cleanup_expired_restrictions(): Удалено истекших ограничений - {deleted_count}', prefix='info')
    except Exception as e:
        logs.record(f'schedulers: cleanup_expired_restrictions(): error = {e}', prefix='unexpected')

cleanup_expired_restrictions: AsyncIOScheduler = AsyncIOScheduler()
cleanup_expired_restrictions.add_job(restrictions_cleanup_expired, "interval", seconds=60)