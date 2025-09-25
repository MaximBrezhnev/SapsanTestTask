import logging
import uuid

from src.schemas import StatusEnum
from tasks import tasks_constants
from tasks.celery_worker import celery_worker, worker_loop
from tasks.service import TasksService


@celery_worker.task(
    bind=True,
    max_retries=tasks_constants.CELERY_DEFAULT_MAX_RETRIES,
    default_retry_delay=tasks_constants.CELERY_DEFAULT_RETRY_DELAY,
)
def index_document_task(
    self,
    document_id: uuid.UUID
) -> None:
    """
    Фоновая задача индексации документа.
    """

    service = TasksService()

    try:
        worker_loop.run_until_complete(
            service.build_index_from_text(document_id=document_id)
        )

    except Exception as exc:
        if self.request.retries == self.max_retries:
            worker_loop.run_until_complete(
                service.update_document_status(
                    document_id=document_id,
                    indexing_status=StatusEnum.error
                )
            )

            logging.exception(f"Exception: {exc}")
            logging.info(f"Arguments: {locals()}")
            logging.info(
                "This was last retry {}/{}".format(
                    self.request.retries, self.max_retries
                )
            )
            raise exc
        else:
            logging.exception(f"Exception: {exc}")
            logging.info(f"Arguments: {locals()}")
            logging.info(
                "Retrying {}/{}".format(self.request.retries, self.max_retries)
            )
            self.retry(exc=exc)


@celery_worker.task(
    bind=True,
    max_retries=tasks_constants.CELERY_DEFAULT_MAX_RETRIES,
    default_retry_delay=tasks_constants.CELERY_DEFAULT_RETRY_DELAY,
)
def answer_question_task(
    self,
    question_id: uuid.UUID,
    document_id: uuid.UUID,
    question_text: str,
) -> None:
    """
    Фоновая задача ответа на вопрос по индексированному документу.
    """

    service = TasksService()

    try:
        worker_loop.run_until_complete(
            service.answer_question(
                document_id=document_id,
                question_id=question_id,
                question_text=question_text,
            )
        )
    except Exception as exc:
        if self.request.retries == self.max_retries:

            worker_loop.run_until_complete(
                service.update_question(
                    question_id=question_id,
                    status=StatusEnum.error,
                )
            )

            logging.exception(f"Exception: {exc}")
            logging.info(f"Arguments: {locals()}")
            logging.info(
                "This was last retry {}/{}".format(
                    self.request.retries, self.max_retries
                )
            )
            raise exc
        else:
            logging.exception(f"Exception: {exc}")
            logging.info(f"Arguments: {locals()}")
            logging.info(
                "Retrying {}/{}".format(self.request.retries, self.max_retries)
            )
            self.retry(exc=exc)
