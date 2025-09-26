from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
VECTORS_DIR = BASE_DIR / "vectors"

ENV_DIR = Path(__file__).parent.resolve()
ENV_FILE = ENV_DIR / ".env"


# Celery
CELERY_DEFAULT_MAX_RETRIES: int = 5
CELERY_DEFAULT_RETRY_DELAY: int = 5
