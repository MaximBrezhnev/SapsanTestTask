import shutil
import uuid

from fastapi import UploadFile
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src import exceptions, constants
from src import celery_worker
from src.db.dao import QuestionDAO
from src.schemas import UploadedDocumentReadSchema, QuestionCreateSchema, AskedQuestionReadSchema, StatusEnum, \
    QuestionReadSchema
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
            task_name="tasks.tasks.index_document_task",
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

        try:
            question_db = QuestionModel(
                question_text=question_data.question_text, document_id=document_id,
            )
            db_session.add(question_db)
            await db_session.commit()

        except IntegrityError:
            raise exceptions.DocumentNotFound from None

        await celery_worker.send_task_async(
            task_name="tasks.tasks.answer_question_task",
            kwargs={
                "question_id": question_db.id,
                "question_text": question_db.question_text,
                "document_id": document_id,
            },
        )

        return AskedQuestionReadSchema(id=question_db.id)

    @staticmethod
    async def get_question(
        question_id: uuid.UUID,
        db_session: AsyncSession,
    ) -> QuestionReadSchema:
        """"""

        question_data = await QuestionDAO.get_by_id(
            question_id=question_id, db_session=db_session,
        )

        if question_data is None:
            raise exceptions.QuestionNotFound

        return QuestionReadSchema(**question_data)