from fastapi import FastAPI

from src.router import documents_router
from src.src_config import src_settings

app = FastAPI(title=src_settings.APP_TITLE)
app.include_router(documents_router, prefix="/api/v1")
