import pytest

from tasks import process_document


def test_process_document_marks_ready(monkeypatch):
    statuses = []
    monkeypatch.setattr(
        "tasks.update_status", lambda doc_id, status: statuses.append(status)
    )
    monkeypatch.setattr(
        "tasks.chunk_document", lambda doc_id: {"doc_id": doc_id, "count": 3}
    )
    monkeypatch.setattr(
        "tasks.embed_document",
        lambda doc_id: {"doc_id": doc_id, "count": 3, "dim": 512},
    )

    result = process_document.run(7)

    assert statuses == ["processing", "ready"]
    assert result == {"doc_id": 7, "chunks": 3, "dim": 512}


def test_process_document_marks_failed(monkeypatch):
    statuses = []
    monkeypatch.setattr(
        "tasks.update_status", lambda doc_id, status: statuses.append(status)
    )

    def boom(doc_id):
        raise RuntimeError("boom")

    monkeypatch.setattr("tasks.chunk_document", boom)

    with pytest.raises(RuntimeError):
        process_document.run(7)

    assert statuses == ["processing", "failed"]
