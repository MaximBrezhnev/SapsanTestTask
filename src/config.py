from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_TITLE: str


settings = Settings()