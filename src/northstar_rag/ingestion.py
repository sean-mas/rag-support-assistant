"""Load the Markdown knowledge base and cut it into citable chunks."""

import re
from dataclasses import dataclass
from pathlib import Path

from .config import KB_DIR, Settings

MAX_PARAGRAPH_WORDS = 120  # longer paragraphs fall back to word windows


@dataclass(frozen=True)
class Document:
    document_id: str  # file name without .md, the ID answers cite
    title: str  # the H1 heading
    paragraphs: tuple[str, ...]


@dataclass(frozen=True)
class Chunk:
    chunk_id: str  # f"{document_id}-{position}"
    document_id: str
    title: str
    position: int  # 0-based order inside its document
    text: str

    @property
    def embed_text(self) -> str:
        """Text sent to the embedder: the title adds topic words to short chunks."""
        return f"{self.title}. {self.text}"


def load_documents(kb_dir: Path = KB_DIR) -> list[Document]:
    docs = []
    for path in sorted(kb_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        title_match = re.search(r"^#\s+(.+)$", raw, flags=re.M)
        title = title_match.group(1).strip() if title_match else path.stem
        body = re.sub(r"^#\s+.+$", "", raw, count=1, flags=re.M)
        # paragraphs are separated by blank lines; hard-wrapped lines are joined
        paragraphs = tuple(
            " ".join(block.split()) for block in re.split(r"\n\s*\n", body) if block.strip()
        )
        docs.append(Document(path.stem, title, paragraphs))
    if not docs:
        raise FileNotFoundError(f"No Markdown sources in {kb_dir}")
    return docs


def _windows(words: list[str], size: int, overlap: int) -> list[str]:
    step = max(1, size - overlap)
    out = []
    for start in range(0, len(words), step):
        out.append(" ".join(words[start : start + size]))
        if start + size >= len(words):
            break
    return out


def chunk_document(doc: Document, settings: Settings) -> list[Chunk]:
    if settings.chunker == "whole":
        pieces = [" ".join(doc.paragraphs)]
    elif settings.chunker == "fixed":
        words = " ".join(doc.paragraphs).split()
        pieces = _windows(words, settings.chunk_words, settings.overlap_words)
    elif settings.chunker == "paragraph":
        pieces = []
        for para in doc.paragraphs:
            words = para.split()
            if len(words) <= MAX_PARAGRAPH_WORDS:
                pieces.append(para)
            else:
                pieces.extend(_windows(words, MAX_PARAGRAPH_WORDS, 20))
    else:
        raise ValueError(f"Unknown chunker {settings.chunker!r}")
    return [
        Chunk(f"{doc.document_id}-{i}", doc.document_id, doc.title, i, text)
        for i, text in enumerate(pieces)
    ]


def build_chunks(settings: Settings, kb_dir: Path = KB_DIR) -> list[Chunk]:
    return [c for doc in load_documents(kb_dir) for c in chunk_document(doc, settings)]
