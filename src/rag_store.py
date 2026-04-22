# src/rag_store.py
import chromadb
from sentence_transformers import SentenceTransformer

from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL_PATH

QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："

_model = None
_col = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_PATH)
    return _model

def get_collection():
    global _col
    if _col is None:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _col = client.get_collection(name=COLLECTION_NAME)
    return _col

def retrieve_policy(question: str, k: int = 4):
    """返回 top-k chunk（含 text/meta/distance）"""
    model = get_model()
    col = get_collection()

    q_emb = model.encode([QUERY_INSTRUCTION + question], normalize_embeddings=True)
    res = col.query(
        query_embeddings=q_emb.tolist(),
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    for text, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        hits.append({
            "text": text,
            "meta": meta,
            "distance": float(dist),
        })
    return hits
