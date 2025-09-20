import uuid

from tasks import tasks_constants
from tasks.celery_worker import celery_worker, worker_loop
from tasks.indexing.indexing_service import IndexingService


@celery_worker.task
def index_document_task(document_id: uuid.UUID) -> None:
    """

    """

    indexing_service = IndexingService(document_id=document_id)

    document_text = indexing_service.extract_text_from_document()
    worker_loop.run_until_complete(
        indexing_service.build_index_from_text(text=document_text)
    )

