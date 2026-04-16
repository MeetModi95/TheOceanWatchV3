from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from ..services.noaa_refresh_service import refresh_all_stations_cache

scheduler = BackgroundScheduler()


def start_scheduler():
    if scheduler.running:
        return

    print("🚀 Scheduler started")

    scheduler.add_job(
        refresh_all_stations_cache,
        trigger=IntervalTrigger(hours=6),
        id="noaa_auto_refresh",
        replace_existing=True,
        max_instances=1,
    )

    scheduler.start()


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)