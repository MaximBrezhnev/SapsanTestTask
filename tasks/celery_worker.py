import asyncio

from celery import Celery

from src.src_config import src_settings

celery_worker = Celery(
    broker=src_settings.RABBITMQ_URL,
)
celery_worker.autodiscover_tasks(["tasks"])

worker_loop = asyncio.get_event_loop()
