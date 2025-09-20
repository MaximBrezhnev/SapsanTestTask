import uuid

from tasks import tasks_constants
from tasks.celery_worker import celery_worker, worker_loop
from tasks.service import TasksService


@celery_worker.task
def index_document_task(document_id: uuid.UUID) -> None:
    """

    """

    service = TasksService()
    worker_loop.run_until_complete(
        service.build_index_from_text(document_id=document_id)
    )


@celery_worker.task
def answer_question_task(
    question_id: uuid.UUID,
    document_id: uuid.UUID,
    question_text: str,
) -> None:
    """"""

    service = TasksService()
    worker_loop.run_until_complete(
        service.answer_question(
            document_id=document_id,
            question_id=question_id,
            question_text=question_text,
        )
    )