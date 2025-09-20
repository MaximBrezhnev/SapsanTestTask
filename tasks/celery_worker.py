import asyncio

from celery import Celery

from src.src_config import src_settings

celery_worker = Celery(
    broker=src_settings.REDIS_BROKER_URL,
)
worker_loop = asyncio.get_event_loop()