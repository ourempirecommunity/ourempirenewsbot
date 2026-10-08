from apscheduler.schedulers.asyncio import AsyncIOScheduler

from .. import log
from ..singleton import get_db


async def restrictions_activate_null_reason_forgive_func() -> None:
    db = get_db()

    try:
        activated_count = await db.restrictions.activate_null_reason_forgive()
        if activated_count > 0:
            log.record(f'schedulers: activate_null_reason_forgive_func(): Активировано наказаний без причины снятия - {activated_count}', prefix='info')
    except Exception as e:
        log.record(f'schedulers: activate_null_reason_forgive_func(): error = {e}', prefix='unexpected')

activate_null_reason_forgive_restrictions: AsyncIOScheduler = AsyncIOScheduler()
activate_null_reason_forgive_restrictions.add_job(restrictions_activate_null_reason_forgive_func, "interval", hours=24)