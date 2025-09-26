import uuid

from docx import Document
from langchain.chains.retrieval_qa.base import RetrievalQA
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_core.documents import Document as LangchainDocument
from langchain_gigachat import GigaChat
from langchain_huggingface import HuggingFaceEndpointEmbeddings

from src import src_constants
from src.db.dao import DocumentDAO, QuestionDAO
from src.schemas import StatusEnum
from tasks import tasks_constants
from tasks.db_session import tasks_db_session
from tasks.tasks_config import tasks_settings


class TasksService:
    """Сервисный слой фоновых задач."""

    @staticmethod
    def _create_vectorstore() -> Chroma:
        """
        Создать и вернуть объект векторного хранилища `Chroma`,
        предварительно задав функцию формирования эмбеддингов.
        """

        embedding_function = HuggingFaceEndpointEmbeddings(
            model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            huggingfacehub_api_token=tasks_settings.HUGGING_FACE_HUB_API_TOKEN,
        )

        return Chroma(
            collection_name="document_qa",
            embedding_function=embedding_function,
            persist_directory=tasks_constants.VECTORS_DIR,
        )

    @staticmethod
    def _get_document_text(document_id: uuid.UUID) -> str:
        """Извлечь текст из документа."""

        doc_path = src_constants.DOCUMENTS_DIR / f"{document_id}.docx"
        doc = Document(doc_path)
        return "\n".join(p.text for p in doc.paragraphs)

    @staticmethod
    async def update_document_status(
        document_id: uuid.UUID, indexing_status: StatusEnum
    ) -> None:
        """Вызывать DAO для обновления статуса индексирования документа."""

        async with tasks_db_session() as db_session:
            await DocumentDAO.update(
                obj_id=document_id,
                db_session=db_session,
                values={"indexing_status": indexing_status},
            )
            await db_session.commit()

    @staticmethod
    async def update_question(
        question_id: uuid.UUID, status: StatusEnum, answer_text: str | None = None
    ) -> None:
        """Вызывать DAO для обновления данных ответа на вопрос."""

        values = {"status": status}
        if answer_text is not None:
            values.update({"answer_text": answer_text})

        async with tasks_db_session() as db_session:
            await QuestionDAO.update(
                obj_id=question_id, db_session=db_session, values=values
            )
            await db_session.commit()

    async def build_index_from_text(self, document_id: uuid.UUID) -> None:
        """
        Проиндексировать текст документа. Записать результаты в
        векторное хранилище Chroma.

        По итогам индексации изменить статус документа в БД.
        """

        text = self._get_document_text(document_id=document_id)
        if not text.strip():
            raise ValueError("Текст документа пуст")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=tasks_settings.CHUNK_SIZE,
            chunk_overlap=tasks_settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        chunks = splitter.split_text(text)
        if not chunks:
            raise ValueError("Не удалось разбить текст на чанки")

        documents = [
            LangchainDocument(
                page_content=chunk, metadata={"document_id": str(document_id)}
            )
            for chunk in chunks
        ]
        ids = [str(uuid.uuid4()) for _ in range(len(chunks))]

        vectorstore = self._create_vectorstore()
        vectorstore.add_documents(documents=documents, ids=ids)

        await self.update_document_status(
            document_id=document_id, indexing_status=StatusEnum.completed
        )

    async def answer_question(
        self, question_id: uuid.UUID, document_id: uuid.UUID, question_text: str
    ) -> None:
        """
        Ответить на вопрос по индексированному документу.

        Сохранить ответ на вопрос и изменить статус вопроса в БД.
        """

        vectorstore = self._create_vectorstore()
        retriever = vectorstore.as_retriever(
            search_kwargs={
                "k": tasks_settings.VECTORSTORE_TOP_K,
                "filter": {"document_id": str(document_id)},
            }
        )

        llm = GigaChat(
            model="GigaChat-2-Max",
            credentials=tasks_settings.GIGACHAT_CREDENTIALS,
            verify_ssl_certs=False,
        )

        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=retriever,
            return_source_documents=False,
        )

        result = qa_chain.invoke(
            {"query": tasks_settings.LLM_PROMPT.format(question=question_text)}
        )
        answer_text = result.get("result", "").strip()

        await self.update_question(
            question_id=question_id,
            answer_text=answer_text,
            status=StatusEnum.completed,
        )
