from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .. import log
from ..singleton import get_db


async def restrictions_cleanup_expired() -> None:
    db = get_db()

    try:
        deleted_count = await db.restrictions.delete_expired()
        if deleted_count > 0:
            log.record(f'schedulers: cleanup_expired_restrictions(): Удалено истекших ограничений - {deleted_count}', prefix='info')
    except Exception as e:
        log.record(f'schedulers: cleanup_expired_restrictions(): error = {e}', prefix='unexpected')

cleanup_expired_restrictions: AsyncIOScheduler = AsyncIOScheduler()
cleanup_expired_restrictions.add_job(restrictions_cleanup_expired, "interval", seconds=60)