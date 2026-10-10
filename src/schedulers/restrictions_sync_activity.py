from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .. import log
from ..singleton import get_db


async def restrictions_sync_activity_func() -> None:
    db = get_db()

    try:
        activated_count = await db.restrictions.sync_activity()
        if activated_count > 0:
            log.record(f'schedulers: activate_null_reason_forgive_func(): Активировано наказаний без причины снятия - {activated_count}', prefix='info')
    except Exception as e:
        log.record(f'schedulers: activate_null_reason_forgive_func(): error = {e}', prefix='unexpected')

sync_activity_restrictions: AsyncIOScheduler = AsyncIOScheduler()
sync_activity_restrictions.add_job(restrictions_sync_activity_func, "interval", hours=24)