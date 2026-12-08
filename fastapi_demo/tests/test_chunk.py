import pytest

from services.chunk_service import split_text


def test_empty_text_returns_empty_list():
    assert split_text("") == []
    assert split_text("   \n\t ") == []


def test_short_text_stays_in_one_chunk():
    text = "第一段。第二段很短。"
    chunks = split_text(text)
    assert len(chunks) == 1
    assert chunks[0] == text


def test_every_chunk_is_within_limit():
    text = "这是一个用来测试切片的句子。" * 300
    chunks = split_text(text, chunk_size=100, overlap=20)
    assert len(chunks) > 1
    for c in chunks:
        assert len(c) <= 100


def test_neighbors_overlap_by_exact_length():
    text = "甲" * 30 + "。" + "乙" * 30 + "。" + "丙" * 30 + "。"
    chunks = split_text(text, chunk_size=50, overlap=10)
    assert len(chunks) >= 2
    for prev, cur in zip(chunks, chunks[1:]):
        assert cur.startswith(prev[-10:])


def test_sentence_longer_than_limit_is_hard_split():
    text = "a" * 1000
    chunks = split_text(text, chunk_size=100, overlap=20)
    assert all(len(c) <= 100 for c in chunks)
    assert len(chunks) >= 10


def test_overlap_must_be_smaller_than_chunk_size():
    with pytest.raises(ValueError):
        split_text("任意内容", chunk_size=50, overlap=50)