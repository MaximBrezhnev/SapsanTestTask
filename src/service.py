import shutil
import uuid

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from src import exceptions, constants
from src import celery_worker
from src.schemas import UploadedDocumentReadSchema, QuestionCreateSchema, AskedQuestionReadSchema, StatusEnum
from src.db.models import DocumentModel, QuestionModel


class DocumentService:
    """
    Сервисный слой приложения.
    """

    @staticmethod
    async def upload_document(
        db_session: AsyncSession,
        document: UploadFile,
    ) -> UploadedDocumentReadSchema:
        """"""

        if document.filename.split(".")[-1] != "docx":
            raise exceptions.InvalidDocumentExtension

        document_id = uuid.uuid4()
        constants.DOCUMENTS_DIR.makedir(parents=True, exist_ok=True)
        document_path = constants.DOCUMENTS_DIR / str(document_id)
        with open(document_path, "wb") as buffer:
            shutil.copyfileobj(document.file, buffer)

        document_db = DocumentModel(id=document_id)
        db_session.add(document_db)

        await celery_worker.send_task_async(
            task_name="tasks.indexing.indexing_tasks.index_document_task",
            kwargs={
                "document_id": document_id
            },
        )

        await db_session.commit()
        return UploadedDocumentReadSchema(id=document_id)

    @staticmethod
    async def ask_question(
        question_data: QuestionCreateSchema,
        document_id: uuid.UUID,
        db_session: AsyncSession,
    ) -> AskedQuestionReadSchema:
        """"""

        question_db = QuestionModel(
            question_text=question_data.question_text, document_id=document_id,
        )
        db_session.add(question_db)

        await celery_worker.send_task_async(
            task_name=...,
            kwargs={
                "": ...
            },
        )

        await db_session.commit()
        return AskedQuestionReadSchema(id=question_db.id, status=StatusEnum.in_progress)

