# app/services/indexing.py
from pathlib import Path
from typing import List, Optional
from io import BytesIO
import uuid

import docx
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document as LangchainDocument

from src import src_constants
from src.db.dao import DocumentDAO
from src.schemas import StatusEnum
from tasks import tasks_constants
from tasks.celery_worker import worker_loop
from tasks.db_session import tasks_db_session


class IndexingService:
    def __init__(self, document_id: uuid.UUID):
        self.document_id = document_id

    def extract_text_from_document(self) -> str:
        """"""

        with open(src_constants.DOCUMENTS_DIR / self.document_id, encoding="utf-8") as document:
            return document.read()

    async def build_index_from_text(self, text: str) -> None:
        """"""

        if not text.strip():
            raise ValueError("Текст документа пуст")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_text(text)
        if not chunks:
            raise ValueError("Не удалось разбить текст на чанки")

        ids = [uuid.uuid4() for _ in range(len(chunks))]
        metadata = [
            {
                "document_id": self.document_id,
                "chunk_index": i,
                "source": "uploaded_docx",
            }
            for i in range(len(chunks))
        ]

        documents = [
            LangchainDocument(page_content=chunk, metadata=meta)
            for chunk, meta in zip(chunks, metadata)
        ]

        vectorstore = Chroma(
            collection_name="document_qa",
            embedding_function=HuggingFaceEmbeddings(
                model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
                model_kwargs={"device": "cpu"},
                encode_kwargs={"normalize_embeddings": True},
            ),
            persist_directory=tasks_constants.VECTORS_DIR,
        )
        vectorstore.add_documents(documents=documents, ids=ids)

        async with tasks_db_session() as db_session:
            await DocumentDAO.update_status(
                obj_id=self.document_id,
                db_session=db_session,
                status=StatusEnum.completed
            )
            await db_session.commit()


