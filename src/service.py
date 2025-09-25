import shutil
import uuid

from fastapi import UploadFile
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

import tasks.service
from src import exceptions, src_constants
from src import celery_broker
from src.db.dao import QuestionDAO, DocumentDAO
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
        """
        Загрузить документ.

        Создает в БД запись о документе, загружает его в локальное хранилище и
        отправляет в брокер фоновую задачу по его индексированию.

        Raises:
            InvalidDocumentExtension: Некорректное расширение документа. Допустим только формат `docx`
                `HTTP_400_BAD_REQUEST`.
        """

        if document.filename.split(".")[-1] != "docx":
            raise exceptions.InvalidDocumentExtension

        document_id = uuid.uuid4()
        src_constants.DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
        document_path = src_constants.DOCUMENTS_DIR / f"{str(document_id)}.docx"
        with open(document_path, "wb") as buffer:
            shutil.copyfileobj(document.file, buffer)

        document_db = DocumentModel(id=document_id)
        db_session.add(document_db)

        await celery_broker.send_task_async(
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
        """
        Задать вопрос по документу с переданным `document_id`.

        Создает запись о вопросе в БД. Отправляет в брокер фоновую задачу
        по генерации ответа на вопрос.

        Raises:
            DocumentNotFound: Документ с переданным `id` не найден `HTTP_404_NOT_FOUND`.
        """

        document_exists = await DocumentDAO.check_if_completed_doc_exists(
            document_id=document_id, db_session=db_session,
        )
        if not document_exists:
            raise exceptions.DocumentNotFound

        question_db = QuestionModel(
            question_text=question_data.question_text, document_id=document_id,
        )
        db_session.add(question_db)
        await db_session.commit()

        await celery_broker.send_task_async(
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
        """
         Получить данные вопроса с переданным `question_id`.

        Raises:
            QuestionNotFound: Вопрос с переданным `id` не найден `HTTP_404_NOT_FOUND`.
        """

        question_data = await QuestionDAO.get_by_id(
            question_id=question_id, db_session=db_session,
        )

        if question_data is None:
            raise exceptions.QuestionNotFound

        return QuestionReadSchema(**question_data)