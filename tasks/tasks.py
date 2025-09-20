import uuid

from tasks import tasks_constants
from tasks.celery_worker import celery_worker, worker_loop
from tasks.service import TasksService


@celery_worker.task
def index_document_task(document_id: uuid.UUID) -> None:
    """

    """

    indexing_service = TasksService(document_id=document_id)

    worker_loop.run_until_complete(
        indexing_service.build_index_from_text()
    )


@celery_worker.task
def answer_question_task(
    question_id: uuid.UUID,
    document_id: uuid.UUID,
    question_text: str,
) -> None:
    """"""

    indexing_service = TasksService(document_id=document_id)