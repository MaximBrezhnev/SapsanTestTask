import asyncio

from celery import Celery

from src.src_config import src_settings

celery_broker = Celery(broker=src_settings.RABBITMQ_URL)


async def send_task_async(
    task_name: str,
    kwargs: dict,
) -> None:
    """Отправить задачу в Celery, используя `asyncio.to_thread()`."""

    await asyncio.to_thread(
        celery_broker.send_task,
        name=task_name,
        kwargs=kwargs,
    )
