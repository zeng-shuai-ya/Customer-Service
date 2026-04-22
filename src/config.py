import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]

try:
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:
    pass


def getenv(name: str, default: str) -> str:
    return os.getenv(name, default)


MYSQL_CONFIG = {
    "host": getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(getenv("MYSQL_PORT", "3306")),
    "user": getenv("MYSQL_USER", "root"),
    "password": getenv("MYSQL_PASSWORD", "root123"),
    "database": getenv("MYSQL_DATABASE", "ecommerce_db"),
    "charset": "utf8mb4",
}

CHROMA_DIR = getenv("CHROMA_DIR", str(BASE_DIR / "rag_db"))
COLLECTION_NAME = getenv("CHROMA_COLLECTION", "ecommerce_policy_kb")
EMBEDDING_MODEL_PATH = getenv(
    "EMBEDDING_MODEL_PATH",
    str(BASE_DIR / "model" / "embedding" / "BAAI" / "bge-large-zh-v1___5"),
)

DEEPSEEK_API_BASE = getenv("DEEPSEEK_API_BASE", "https://api.deepseek.com/v1")
