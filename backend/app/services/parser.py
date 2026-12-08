import io
import re

import pdfplumber
from fastapi import HTTPException


def extract_pdf_text(data: bytes) -> str:
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = [(page.extract_text() or "") for page in pdf.pages]
    except Exception:
        raise HTTPException(422, "Could not read this PDF")
    text = clean_text("\n".join(pages))
    if len(text) < 50:
        raise HTTPException(422, "No readable text found (scanned PDFs are not supported yet)")
    return text


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_sentences(text: str, min_len: int = 25, max_len: int = 400) -> list[str]:
    """Cheap sentence/bullet splitter: resumes are mostly bullets, not prose."""
    parts = re.split(r"(?<=[.!?])\s+|\n+|[•▪●◦]", text)
    out = []
    for p in parts:
        p = p.strip(" -–—\t")
        if min_len <= len(p) <= max_len:
            out.append(p)
    return out
