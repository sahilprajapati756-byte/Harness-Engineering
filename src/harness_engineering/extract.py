"""Turn source files into plain text that both the model and the checker read.

Scoring and quote checking must look at the same text, otherwise a correct
quote can fail (or a wrong one pass) because two readers saw different words.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class ExtractError(Exception):
    pass


def _docx_text(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as zf:
            xml = zf.read("word/document.xml")
    except (zipfile.BadZipFile, KeyError) as exc:
        raise ExtractError(f"{path.name} is not a readable .docx file ({exc})") from None
    root = ElementTree.fromstring(xml)
    paragraphs = []
    for p in root.iter(f"{_W}p"):
        parts = []
        for node in p.iter():
            if node.tag == f"{_W}t" and node.text:
                parts.append(node.text)
            elif node.tag == f"{_W}tab":
                parts.append("\t")
            elif node.tag in (f"{_W}br", f"{_W}cr"):
                parts.append("\n")
        paragraphs.append("".join(parts))
    return "\n".join(paragraphs)


def _pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader  # type: ignore
    except ImportError:
        raise ExtractError(
            "Reading PDFs needs the optional 'pypdf' package. Install it with:\n"
            "  pip install \"harness-engineering[pdf]\"   (or: pip install pypdf)"
        ) from None
    try:
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception as exc:  # pypdf raises many exception types for damaged files
        raise ExtractError(f"{path.name} could not be read as a PDF ({exc})") from None
    text = "\n\n".join(pages)
    if not text.strip():
        raise ExtractError(f"{path.name} has no extractable text (it may be a scanned image). Review it by hand.")
    return text


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in (".txt", ".md", ".markdown", ".csv", ".json", ".eml"):
        text = path.read_text(encoding="utf-8", errors="replace")
    elif suffix == ".docx":
        text = _docx_text(path)
    elif suffix == ".pdf":
        text = _pdf_text(path)
    else:
        raise ExtractError(f"don't know how to read {suffix} files")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    if not text.strip():
        raise ExtractError(f"{path.name} is empty")
    return text
