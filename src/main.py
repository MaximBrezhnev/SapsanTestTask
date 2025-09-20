from fastapi import FastAPI

from src.api.v1.documents_router import documents_router
from src.config import src_settings

app = FastAPI(title=src_settings.APP_TITLE)
app.include_router(documents_router, prefix="/api/v1")


