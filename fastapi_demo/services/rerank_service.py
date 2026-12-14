"""重排序：bge-reranker-base（CrossEncoder），懒加载单例。"""

import os
import threading

os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

MODEL_NAME = "BAAI/bge-reranker-base"
BATCH_SIZE = 16

_model = None
_lock = threading.Lock()


def get_model():
    """第一次调用时才 import + 加载模型，之后复用。"""
    global _model
    if _model is None:
        with _lock:
            if _model is None:
                from sentence_transformers import CrossEncoder

                _model = CrossEncoder(MODEL_NAME)
    return _model


def rerank(question, hits, top_k=None):
    """用 CrossEncoder 给 (question, content) 打分，按分数降序返回；不改入参。"""
    if not hits:
        return []

    model = get_model()
    pairs = [(question, hit["content"]) for hit in hits]
    # num_labels=1 时 CrossEncoder 默认用 Sigmoid，scores 已经是 0~1
    scores = model.predict(
        pairs,
        batch_size=BATCH_SIZE,
        show_progress_bar=False,
    )
    ranked = sorted(zip(scores, hits), key=lambda item: float(item[0]), reverse=True)
    result = [
        {**hit, "score": round(float(score), 4)}
        for score, hit in ranked
    ]
    if top_k is not None:
        result = result[:top_k]
    return result
