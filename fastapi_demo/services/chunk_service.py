"""文本切片：按句子打包，块之间留重叠。"""

import re
from dao.chunks_dao import replace_chunks
from dao.documents_dao import find_by_id

CHUNK_SIZE = 400
OVERLAP = 50

# 在句末标点之后切开；(?<=...) 是零宽断言，标点本身留在前一段里
_SENTENCE_END = re.compile(r"(?<=[。！？!?；;\n])")


def split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = OVERLAP) -> list[str]:
    """把正文切成片段列表。

    chunk_size: 每片含重叠在内不超过的字数
    overlap:    相邻片段重叠的字数
    """
    if overlap >= chunk_size:
        raise ValueError("overlap 必须小于 chunk_size")

    text = text.strip()
    if not text:
        return []

    sentences = [s for s in _SENTENCE_END.split(text) if s.strip()]
    parts = _pack(sentences, chunk_size - overlap)

    result = [parts[0]]
    for i in range(1, len(parts)):
        tail = parts[i - 1][-overlap:] if overlap else ""
        result.append(tail + parts[i])
    return result


def _pack(sentences: list[str], size: int) -> list[str]:
    """把句子贪心装进不超过 size 的桶；超长句先硬切。"""
    out = []
    buf = ""
    for s in sentences:
        while len(s) > size:
            if buf:
                out.append(buf)
                buf = ""
            out.append(s[:size])
            s = s[size:]
        if len(buf) + len(s) <= size:
            buf += s
        else:
            out.append(buf)
            buf = s
    if buf:
        out.append(buf)
    return out


class DocumentNotFoundError(Exception):
    """要切片的文档不存在。"""

    def __init__(self, doc_id):
        self.doc_id = doc_id
        super().__init__(f"document not found: {doc_id}")


def chunk_document(doc_id):
    """读文档 -> 切片 -> 同一事务落库，返回切了多少片。"""
    doc = find_by_id(doc_id)
    if doc is None:
        raise DocumentNotFoundError(doc_id)

    chunks = split_text(doc["content"])
    replace_chunks(doc_id, chunks)
    return {"doc_id": doc_id, "count": len(chunks)}