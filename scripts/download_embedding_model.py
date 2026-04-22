import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modelscope import snapshot_download

from src.config import EMBEDDING_MODEL_PATH


def main() -> None:
    target_dir = os.path.dirname(EMBEDDING_MODEL_PATH)
    os.makedirs(target_dir, exist_ok=True)
    model_dir = snapshot_download("BAAI/bge-large-zh-v1.5", cache_dir=target_dir)
    print(f"Embedding model downloaded: {model_dir}")
    print(f"Set EMBEDDING_MODEL_PATH={model_dir} if it differs from .env.example")


if __name__ == "__main__":
    main()
