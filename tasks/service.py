# app/services/indexing.py
from pathlib import Path
from typing import List, Optional
from io import BytesIO
import uuid

import docx
from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_community.llms.huggingface_endpoint import HuggingFaceEndpoint
from langchain_core.documents import Document as LangchainDocument

from src import src_constants
from src.db.dao import DocumentDAO, QuestionDAO
from src.schemas import StatusEnum
from tasks import tasks_constants
from tasks.celery_worker import worker_loop
from tasks.db_session import tasks_db_session


class TasksService:
    def __init__(self, document_id: uuid.UUID):
        self.document_id = document_id

    @staticmethod
    def _create_vectorstore() -> Chroma:
        """"""

        embedding_function = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

        return Chroma(
            collection_name="document_qa",
            embedding_function=embedding_function,
            persist_directory=tasks_constants.VECTORS_DIR,
        )

    async def build_index_from_text(self) -> None:
        """"""

        with open(src_constants.DOCUMENTS_DIR / self.document_id, encoding="utf-8") as document:
            text =  document.read()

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

        vectorstore = self._create_vectorstore()
        vectorstore.add_documents(documents=documents, ids=ids)

        async with tasks_db_session() as db_session:
            await DocumentDAO.update(
                obj_id=self.document_id,
                db_session=db_session,
                values={"status": StatusEnum.completed}
            )
            await db_session.commit()

    async def answer_question(
        self,
        question_id: uuid.UUID,
        document_id: uuid.UUID,
        question_text: str
    ) -> None:
        """"""

        vectorstore = self._create_vectorstore()
        retriever = vectorstore.as_retriever(
            search_kwargs={
                "k": 3,
                "filter": {"document_id": str(document_id)}
            }
        )

        llm = HuggingFaceEndpoint(
            model="Qwen/Qwen2.5-7B-Instruct",
            repo_id="Qwen/Qwen2.5-7B-Instruct",
            task="text-generation",
            max_new_tokens=512,
            do_sample=True,
            temperature=0.7,
            huggingfacehub_api_token="YOUR_TOKEN"
        )

        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=False
        )

        result = qa_chain.invoke({"query": question_text})
        answer_text = result.get("result", "").strip()

        async with tasks_db_session() as db_session:
            await QuestionDAO.update(
                obj_id=question_id,
                db_session=db_session,
                values={
                    "status": StatusEnum.completed,
                    "answer_text": answer_text,
                }
            )
            await db_session.commit()