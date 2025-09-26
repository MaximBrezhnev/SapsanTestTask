from pydantic_settings import BaseSettings, SettingsConfigDict

from tasks import tasks_constants


class TasksSettings(BaseSettings):
    """Класс настроек пакета `tasks`."""

    # API
    HUGGING_FACE_HUB_API_TOKEN: str
    GIGACHAT_CREDENTIALS: str

    # Embeddings
    CHUNK_SIZE: int
    CHUNK_OVERLAP: int
    VECTORSTORE_TOP_K: int

    # LLM
    LLM_PROMPT: str

    model_config = SettingsConfigDict(env_file=tasks_constants.ENV_FILE)


tasks_settings = TasksSettings()
