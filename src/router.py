import uuid

from fastapi import APIRouter, File, UploadFile, status
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies import get_db_session
from src.schemas import (
    AskedQuestionReadSchema,
    QuestionCreateSchema,
    QuestionReadSchema,
    UploadedDocumentReadSchema,
)
from src.service import DocumentService

documents_router = APIRouter(prefix="/documents")


@documents_router.post(
    path="", status_code=status.HTTP_201_CREATED, summary="Загрузить документ"
)
async def upload_document(
    document: UploadFile = File(
        description="Файл в формате `.docx` для загрузки",
    ),
    db_session: AsyncSession = Depends(get_db_session),
) -> UploadedDocumentReadSchema:
    """
    Загрузить документ.

    Создает в БД запись о документе, загружает его в локальное хранилище и
    отправляет в брокер фоновую задачу по его индексированию.

    Raises:
        InvalidDocumentExtension: Некорректное расширение документа. Допустим только формат `docx`
            `HTTP_400_BAD_REQUEST`.
    """

    return await DocumentService.upload_document(
        db_session=db_session,
        document=document,
    )


@documents_router.post(
    path="/{document_id}/question",
    status_code=status.HTTP_201_CREATED,
    summary="Задать вопрос",
)
async def ask_question(
    question_data: QuestionCreateSchema,
    document_id: uuid.UUID,
    db_session: AsyncSession = Depends(get_db_session),
) -> AskedQuestionReadSchema:
    """
    Задать вопрос по документу с переданным `document_id`.

    Создает запись о вопросе в БД. Отправляет в брокер фоновую задачу
    по генерации ответа на вопрос.

    Raises:
        DocumentNotFound: Документ с переданным `id` не найден `HTTP_404_NOT_FOUND`.
    """

    return await DocumentService.ask_question(
        question_data=question_data,
        document_id=document_id,
        db_session=db_session,
    )


@documents_router.get(
    path="/questions/{question_id}",
    status_code=status.HTTP_200_OK,
    summary="Получить данные вопроса",
)
async def get_question(
    question_id: uuid.UUID, db_session: AsyncSession = Depends(get_db_session)
) -> QuestionReadSchema:
    """
    Получить данные вопроса с переданным `question_id`.

    Raises:
        QuestionNotFound: Вопрос с переданным `id` не найден `HTTP_404_NOT_FOUND`.
    """

    return await DocumentService.get_question(
        question_id=question_id,
        db_session=db_session,
    )
