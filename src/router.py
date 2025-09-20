import uuid

from fastapi import APIRouter, status, UploadFile, File
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas import UploadedDocumentReadSchema, QuestionCreateSchema, AskedQuestionReadSchema, QuestionReadSchema
from src.dependencies import get_db_session
from src.services.document_service import DocumentService

documents_router = APIRouter(prefix="/documents")

@documents_router.post(
    path="",
    status_code=status.HTTP_201_CREATED,
    summary="Загрузить документ"
)
async def upload_document(
    document: UploadFile = File(
        description="Файл в формате `.docx` для загрузки",
    ),
    db_session: AsyncSession = Depends(get_db_session)
) -> UploadedDocumentReadSchema:
    """

    """

    return await DocumentService.upload_document(
        db_session=db_session, document=document,
    )


@documents_router.post(
    path="/{document_id}",
    status_code=status.HTTP_201_CREATED,
)
async def ask_question(
    question_data: QuestionCreateSchema,
    document_id: uuid.UUID,
    db_session: AsyncSession = Depends(get_db_session)
) -> AskedQuestionReadSchema:
    """"""

    return await DocumentService.ask_question(
        question_data=question_data,
        document_id=document_id,
        db_session=db_session,
    )


@documents_router.get(
    path="/questions/{question_id}",
    status_code=status.HTTP_200_OK,
)
async def get_question(
    question_id: uuid.UUID,
    db_session: AsyncSession = Depends(get_db_session)
) -> QuestionReadSchema:
    """"""

    return await DocumentService.get_question(
        question_id=question_id,
        db_session=db_session,
    )