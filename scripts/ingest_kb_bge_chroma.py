import os, glob, re, hashlib
import yaml
import chromadb
from sentence_transformers import SentenceTransformer
import datetime
import json
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.config import BASE_DIR, CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL_PATH

DATA_DIR = str(BASE_DIR / "data")

# BGE 中文检索指令（用于 query）
QUERY_INSTRUCTION = "为这个句子生成表示以用于检索相关文章："

def parse_front_matter(md_text: str):
    """
    解析 YAML front matter:
    ---
    doc_id: ...
    title: ...
    ---
    正文...
    """
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", md_text, flags=re.S)
    if not m:
        return {}, md_text
    meta = yaml.safe_load(m.group(1)) or {}
    body = m.group(2)
    return meta, body

def split_markdown(body: str, max_chars=900, overlap=150):
    """
    简单切分策略：
    1) 先按二级标题 ## 切段，保留标题上下文
    2) 段落过长再按长度滑窗切
    """
    # 先按 "## " 切（保留分隔符）
    parts = re.split(r"(?m)^(##\s+.*)$", body)
    sections = []
    cur_title = ""
    cur_text = ""
    for p in parts:
        if p.startswith("## "):
            # flush
            if cur_text.strip():
                sections.append((cur_title.strip(), cur_text.strip()))
            cur_title = p.strip()
            cur_text = ""
        else:
            cur_text += p
    if cur_text.strip():
        sections.append((cur_title.strip(), cur_text.strip()))

    # 再把每个 section 做长度切分
    chunks = []
    for title, text in sections:
        full = (title + "\n" + text).strip() if title else text.strip()
        if len(full) <= max_chars:
            chunks.append(full)
            continue
        start = 0
        while start < len(full):
            end = min(len(full), start + max_chars)
            chunk = full[start:end]
            chunks.append(chunk)
            if end == len(full):
                break
            start = max(0, end - overlap)
    return chunks

def make_id(source_path: str, chunk_text: str):
    h = hashlib.sha1((source_path + "\n" + chunk_text).encode("utf-8")).hexdigest()
    return h
def sanitize_value(v):
    # date/datetime -> ISO string
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.isoformat()

    # primitive types allowed by Chroma
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v

    # list is allowed (but its elements must also be supported types)
    if isinstance(v, list):
        return [sanitize_value(x) for x in v]

    # dict/other objects -> JSON string
    return json.dumps(v, ensure_ascii=False)

def sanitize_metadata(meta: dict):
    meta = meta or {}
    return {str(k): sanitize_value(v) for k, v in meta.items()}
def main():
    # 1) 加载本地 embedding 模型
    model = SentenceTransformer(EMBEDDING_MODEL_PATH)
    print("Embedding model loaded.")

    # 2) Chroma 持久化库
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    col = client.get_or_create_collection(name=COLLECTION_NAME)

    # （可选）重建索引：先清空 collection
    # col.delete(where={})

    ids, documents, metadatas = [], [], []

    for fp in glob.glob(os.path.join(DATA_DIR, "*.md")):
        with open(fp, "r", encoding="utf-8") as f:
            md = f.read()

        meta, body = parse_front_matter(md)
        chunks = split_markdown(body, max_chars=900, overlap=150)

        for idx, chunk in enumerate(chunks):
            cid = make_id(fp, chunk)
            ids.append(cid)
            documents.append(chunk)
            safe_meta = sanitize_metadata(meta)
            metadatas.append({
                "source": fp,
                "chunk_index": idx,
                **safe_meta
            })

    # 3) 向量化（对 passage 直接 encode；并归一化）
    embeddings = model.encode(
        documents,
        batch_size=32,
        normalize_embeddings=True,   # 建议与 query 一致，方便用余弦/点积检索 <!--citation:2-->
        show_progress_bar=True
    )

    # 4) 写入 Chroma（显式传 embeddings，避免 Chroma 自己算）
    col.add(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings.tolist(),
    )

    print(f"Done. docs(chunks)={len(documents)}  collection={COLLECTION_NAME}  persist_dir={CHROMA_DIR}")

if __name__ == "__main__":
    main()
