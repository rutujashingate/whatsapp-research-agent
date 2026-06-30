import asyncio

from app.db.session import AsyncSessionLocal
from app.tasks.process_alert_queue import run_process_alert_queue
from app.tasks.watch_hackathons import run_hackathon_watch
from app.tasks.watch_tier1_sources import run_tier1_watch
from app.tasks.watch_tier2_sources import run_tier2_watch
from app.tasks.watch_tier3_sources import run_tier3_watch


async def run_all_tasks() -> None:
    async with AsyncSessionLocal() as session:
        await run_tier1_watch(session)
        await run_hackathon_watch(session)
        await run_tier2_watch(session)
        await run_tier3_watch(session)
        await run_process_alert_queue(session)


if __name__ == "__main__":
    asyncio.run(run_all_tasks())
