from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import logging
from weather_service import fetch_weather_data
from database import save_weather
import os

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()

def fetch_and_store_weather():
    """Background job: Fetch weather and save to database"""
    location = os.getenv('LOCATION', 'London')
    
    try:
        logger.info(f"[SCHEDULER] Running hourly task for {location}")
        weather_data = fetch_weather_data(location)
        save_weather(
            location=weather_data['location'],
            temperature=weather_data['temperature'],
            humidity=weather_data['humidity'],
            description=weather_data['description']
        )
        logger.info(f"[SCHEDULER] ✓ Task completed successfully")
    except Exception as e:
        logger.error(f"[SCHEDULER] ✗ Error in scheduled task: {e}")

def start_scheduler():
    """Start the background scheduler"""
    if not scheduler.running:
        scheduler.add_job(
            fetch_and_store_weather,
            trigger=IntervalTrigger(hours=1),
            id='fetch_weather_job',
            name='Fetch and store weather data every hour',
            replace_existing=True
        )
        scheduler.start()
        logger.info("✓ Scheduler started - will run every hour")

def stop_scheduler():
    """Stop the background scheduler"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("✓ Scheduler stopped")
