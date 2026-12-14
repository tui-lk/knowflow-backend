from services import rerank_service


class FakeModel:
    """替身：按预设分数返回，不加载真模型。"""

    def __init__(self, scores):
        self.scores = scores
        self.pairs = None
        self.batch_size = None
        self.show_progress_bar = None

    def predict(self, pairs, batch_size=None, show_progress_bar=None):
        self.pairs = list(pairs)
        self.batch_size = batch_size
        self.show_progress_bar = show_progress_bar
        return self.scores


def make_hit(doc_id, content="片段"):
    return {"doc_id": doc_id, "idx": 0, "content": content, "score": 0.01}


def test_rerank_sorts_by_score_and_respects_top_k(monkeypatch):
    hits = [make_hit(1, "甲"), make_hit(2, "乙"), make_hit(3, "丙")]
    model = FakeModel([0.2, 0.9, 0.5])
    monkeypatch.setattr(rerank_service, "get_model", lambda: model)

    result = rerank_service.rerank("问题？", hits, top_k=2)

    assert [h["doc_id"] for h in result] == [2, 3]
    assert [h["score"] for h in result] == [0.9, 0.5]
    assert model.pairs == [("问题？", "甲"), ("问题？", "乙"), ("问题？", "丙")]
    assert model.batch_size == rerank_service.BATCH_SIZE
    assert model.show_progress_bar is False
    assert all(h["score"] == 0.01 for h in hits)  # 不改入参


def test_rerank_empty_does_not_load_model(monkeypatch):
    def fail():
        raise AssertionError("空候选不应加载模型")

    monkeypatch.setattr(rerank_service, "get_model", fail)
    assert rerank_service.rerank("问题", []) == []


def test_rerank_without_top_k_returns_all(monkeypatch):
    hits = [make_hit(1), make_hit(2)]
    model = FakeModel([0.3, 0.8])
    monkeypatch.setattr(rerank_service, "get_model", lambda: model)

    result = rerank_service.rerank("问题", hits)

    assert [h["doc_id"] for h in result] == [2, 1]
