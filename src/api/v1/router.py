from fastapi import APIRouter, status, UploadFile, File
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.schemas import UploadedDocumentReadSchema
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
    db_session: AsyncSession = Depends(get_db_session())
) -> UploadedDocumentReadSchema:
    """

    """

    return await DocumentService.upload_document(
        db_session=db_session, document=document,
    )


@documents_router.post(
    path="/{document_id}/question",
    status_code=status.HTTP_201_CREATED,
)
async def ask_question(

):
    pass