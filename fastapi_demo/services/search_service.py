"""检索：问题 -> 向量 -> 与所有片段算余弦 -> TopK。"""

import numpy as np

from dao.chunks_dao import list_with_embeddings
from services.embedding_service import embed_texts


def search(question, top_k=3):
    rows = list_with_embeddings()
    if not rows:
        return []

    matrix = np.vstack([
        np.frombuffer(row["embedding"], dtype=np.float32) for row in rows
    ])
    q = np.array(embed_texts([question])[0], dtype=np.float32)

    scores = matrix @ q             # 两边都已归一化，点积即余弦
    order = np.argsort(-scores)[:top_k]

    return [
        {
            "doc_id": int(rows[i]["doc_id"]),
            "idx": int(rows[i]["idx"]),
            "content": rows[i]["content"],
            "score": round(float(scores[i]), 4),
        }
        for i in order
    ]