import uuid

import pytest

import routers.documents as documents_router
from db import get_connection


@pytest.fixture(autouse=True)
def cleanup():
    yield
    conn = get_connection()
    with conn.cursor() as cur:
        cur.execute("DELETE FROM documents WHERE title LIKE %s", ("pytest-pdf-%",))
    conn.commit()
    conn.close()


@pytest.fixture(autouse=True)
def fake_enqueue(monkeypatch):
    """测试不连 Redis，enqueue 直接返回假 task_id。"""
    monkeypatch.setattr(
        documents_router, "enqueue_process", lambda doc_id, user_id: f"task-{doc_id}"
    )


def make_pdf(text="Hello PDF"):
    """手搓一个最小 PDF：内置 Helvetica + ASCII 文本，够 pypdf 提取。"""
    stream = f"BT\n/F1 18 Tf\n50 200 Td\n({text}) Tj\nET".encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 300] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n"
        + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for i, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + obj + b"\nendobj\n"

    xref_pos = len(out)
    out += b"xref\n0 " + str(len(objects) + 1).encode() + b"\n"
    out += b"0000000000 65535 f \n"
    for offset in offsets[1:]:
        out += f"{offset:010d} 00000 n \n".encode()
    out += (
        b"trailer\n<< /Size " + str(len(objects) + 1).encode() + b" /Root 1 0 R >>\n"
        b"startxref\n" + str(xref_pos).encode() + b"\n%%EOF\n"
    )
    return bytes(out)


def test_pdf_upload_extracts_text(client):
    tag = uuid.uuid4().hex[:8]
    title = f"pytest-pdf-{tag}"
    r = client.post(
        "/documents/pdf",
        files={"file": ("sample.pdf", make_pdf("Hello PDF"), "application/pdf")},
        data={"title": title, "source": "sample.pdf"},
    )
    assert r.status_code == 202, r.text
    data = r.json()
    doc_id = data["doc_id"]
    assert data["task_id"] == f"task-{doc_id}"
    assert data["status"] == "queued"

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT title, content, file_type, source FROM documents WHERE id=%s",
                (doc_id,),
            )
            row = cur.fetchone()
    finally:
        conn.close()
    assert row["title"] == title
    assert "Hello PDF" in row["content"]
    assert row["file_type"] == "pdf"
    assert row["source"] == "sample.pdf"


def test_pdf_defaults_title_to_filename(client):
    tag = uuid.uuid4().hex[:8]
    filename = f"pytest-pdf-{tag}.pdf"
    r = client.post(
        "/documents/pdf",
        files={"file": (filename, make_pdf("Title From Filename"), "application/pdf")},
    )
    assert r.status_code == 202, r.text
    doc_id = r.json()["doc_id"]

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT title FROM documents WHERE id=%s", (doc_id,))
            row = cur.fetchone()
    finally:
        conn.close()
    assert row["title"] == f"pytest-pdf-{tag}"


def test_pdf_duplicate_returns_409(client):
    tag = uuid.uuid4().hex[:8]
    pdf = make_pdf("Same PDF")
    first = client.post(
        "/documents/pdf",
        files={"file": ("same.pdf", pdf, "application/pdf")},
        data={"title": f"pytest-pdf-{tag}-a"},
    )
    assert first.status_code == 202
    second = client.post(
        "/documents/pdf",
        files={"file": ("same.pdf", pdf, "application/pdf")},
        data={"title": f"pytest-pdf-{tag}-b"},
    )
    assert second.status_code == 409
    assert second.json()["code"] == "CONFLICT"


def test_invalid_pdf_returns_400(client):
    tag = uuid.uuid4().hex[:8]
    r = client.post(
        "/documents/pdf",
        files={"file": ("bad.pdf", b"%PDF-1.4\nbroken", "application/pdf")},
        data={"title": f"pytest-pdf-{tag}-bad"},
    )
    assert r.status_code == 400
    assert r.json()["code"] == "BAD_REQUEST"


def test_pdf_too_large_returns_413(client, monkeypatch):
    monkeypatch.setattr(documents_router, "MAX_PDF_BYTES", 10)
    tag = uuid.uuid4().hex[:8]
    r = client.post(
        "/documents/pdf",
        files={"file": ("big.pdf", b"%PDF-1.4" + b"x" * 20, "application/pdf")},
        data={"title": f"pytest-pdf-{tag}-big"},
    )
    assert r.status_code == 413
    assert r.json()["code"] == "PAYLOAD_TOO_LARGE"


def test_pdf_requires_auth(raw_client):
    tag = uuid.uuid4().hex[:8]
    r = raw_client.post(
        "/documents/pdf",
        files={"file": ("sample.pdf", make_pdf(), "application/pdf")},
        data={"title": f"pytest-pdf-{tag}"},
    )
    assert r.status_code == 401
    assert r.json()["code"] == "UNAUTHORIZED"
