"""文本向量化:bge-small-zh-v1.5,懒加载单例。"""
import numpy as np
import os
import threading
from dao.chunks_dao import list_by_doc, save_embeddings
from dao.documents_dao import find_by_id
from services.chunk_service import DocumentNotFoundError

# 必须在 huggingface_hub 第一次联网前设置，指向国内镜像
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

MODEL_NAME = "BAAI/bge-small-zh-v1.5"
DIM = 512

_model = None
_lock = threading.Lock()


def get_model():
    """第一次调用时才 import + 加载模型，之后复用。"""
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from huggingface_hub import snapshot_download
                from sentence_transformers import SentenceTransformer

                # 本地已有缓存就直接用本地文件，避免离线/网络差时元数据检查重试
                try:
                    model_path = snapshot_download(MODEL_NAME, local_files_only=True)
                except Exception:
                    model_path = MODEL_NAME

                _model = SentenceTransformer(model_path)
    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    """把一批文本变成归一化向量，返回纯 list(方便 json/blob)。"""
    if not texts:
        return []
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True, batch_size=32)
    return vectors.tolist()

def embed_document(doc_id):
    """把一篇文档的所有 chunk 向量化并写回。返回处理了几片。"""
    if find_by_id(doc_id) is None:
        raise DocumentNotFoundError(doc_id)

    rows = list_by_doc(doc_id)          # 已按 idx 排序
    if not rows:
        return {"doc_id": doc_id, "count": 0, "dim": DIM}

    vectors = embed_texts([r["content"] for r in rows])
    blobs = [np.float32(v).tobytes() for v in vectors]
    save_embeddings(doc_id, blobs)
    return {"doc_id": doc_id, "count": len(blobs), "dim": DIM}