"""
APScheduler configuration for cron jobs
Schedules daily policy scraping and analysis
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from app.workers.scraper_worker import scrape_and_analyze_all
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


def start_scheduler():
    """Initialize and start the scheduler"""
    settings = get_settings()

    # Schedule daily scraping at 2 AM
    scheduler.add_job(
        scrape_and_analyze_all,
        trigger=CronTrigger(hour=2, minute=0),
        id='daily_policy_scrape',
        name='Daily Policy Scraping and Analysis',
        replace_existing=True
    )

    # Optional: Add interval-based scraping for testing
    # Uncomment for more frequent checks during development
    # scheduler.add_job(
    #     scrape_and_analyze_all,
    #     trigger=IntervalTrigger(hours=settings.scrape_interval_hours),
    #     id='interval_policy_scrape',
    #     name='Interval Policy Scraping',
    #     replace_existing=True
    # )

    scheduler.start()
    logger.info("Policy monitoring scheduler started")
    logger.info("Daily scraping scheduled for 2:00 AM")


def stop_scheduler():
    """Gracefully stop the scheduler"""
    scheduler.shutdown()
    logger.info("Policy monitoring scheduler stopped")


async def trigger_manual_scrape():
    """Manually trigger a scraping job (for API endpoint)"""
    logger.info("Manual scrape triggered")
    await scrape_and_analyze_all()
