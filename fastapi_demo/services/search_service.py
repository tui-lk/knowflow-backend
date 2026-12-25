"""检索：向量路 + 关键词路，RRF 融合，再用 reranker 精排。"""

import numpy as np

from dao.chunks_dao import keyword_search, list_with_embeddings
from services.embedding_service import embed_texts
from services.rerank_service import rerank

RRF_K = 60
CANDIDATE_K = 20


def vector_search(question, top_k, owner_id):
    """向量路：问题 -> 向量 -> 与所有已向量化片段算余弦 -> TopK。"""
    rows = list_with_embeddings(owner_id)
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


def keyword_hits(question, top_k, owner_id):
    """关键词路：把 DAO 的行转成和向量路一样的命中结构。"""
    return [
        {
            "doc_id": int(row["doc_id"]),
            "idx": int(row["idx"]),
            "content": row["content"],
            "score": float(row["score"]),
        }
        for row in keyword_search(question, owner_id, top_k)
    ]


def rrf_fuse(ranked_lists, k=RRF_K, top_k=3):
    """多路排名按 RRF 合并；同一片段（doc_id, idx）只保留一份，分数相加。"""
    scores = {}
    hits = {}
    for ranked in ranked_lists:
        for rank, hit in enumerate(ranked, start=1):
            key = (hit["doc_id"], hit["idx"])
            scores[key] = scores.get(key, 0.0) + 1.0 / (k + rank)
            hits.setdefault(key, hit)

    ordered = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
    return [
        {**hits[key], "score": round(score, 6)}
        for key, score in ordered
    ]


def search(question, top_k=3, *, owner_id):
    """混合检索：两路候选 -> RRF 选 20 条 -> reranker 重排 -> top_k。"""
    candidates = max(top_k, CANDIDATE_K)
    vector_hits = vector_search(question, candidates, owner_id)
    keyword_results = keyword_hits(question, candidates, owner_id)
    fused = rrf_fuse([vector_hits, keyword_results], RRF_K, candidates)
    return rerank(question, fused, top_k)
