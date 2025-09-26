from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = BASE_DIR / "docs"

ENV_DIR = Path(__file__).parent.resolve()
ENV_FILE = ENV_DIR / ".env"
