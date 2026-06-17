import asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.tasks.watch_tier1_sources import run_tier1_watch
from app.tasks.process_alert_queue import run_process_alert_queue


async def run_all_tasks() -> None:
    async with AsyncSessionLocal() as session:
        await run_tier1_watch(session)
        await run_process_alert_queue(session)


if __name__ == "__main__":
    asyncio.run(run_all_tasks())
