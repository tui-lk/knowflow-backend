"""PDF 解析：从上传的字节里提取纯文本。"""

import io

from pypdf import PdfReader


class PdfParseError(Exception):
    """PDF 打不开、被加密，或者没有可提取的文字。"""


def extract_text(data: bytes) -> str:
    """把 PDF 字节转成纯文本；失败时抛 PdfParseError。"""
    if not data:
        raise PdfParseError("PDF 文件为空")
    if b"%PDF" not in data[:1024]:
        raise PdfParseError("不是合法的 PDF 文件")

    try:
        reader = PdfReader(io.BytesIO(data))
        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except Exception as exc:
                raise PdfParseError("PDF 已加密，无法读取") from exc

        pages = []
        for page in reader.pages:
            text = page.extract_text() or ""
            if text.strip():
                pages.append(text.strip())
    except PdfParseError:
        raise
    except Exception as exc:
        raise PdfParseError("PDF 解析失败") from exc

    content = "\n\n".join(pages).strip()
    if not content:
        raise PdfParseError("PDF 里没有可提取的文字")
    return content
