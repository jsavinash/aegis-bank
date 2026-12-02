"""Document pipeline (Pillar 2): parse -> chunk -> embed -> upsert.

Production uses Docling to parse PDFs/office docs; offline uses a stub parser.
Chunking, embedding and upsert are real and deterministic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Protocol

from ..agents.state import EvidenceItem
from .backends import InMemoryVectorStore, VectorStore
from .embeddings import HashEmbedding

_SENTENCE = re.compile(r"(?<=[.!?])\s+")


class DocParser(Protocol):
    def parse(self, path: str) -> str: ...


@dataclass
class InMemoryDocParser:
    """Offline stub parser."""

    def parse(self, path: str) -> str:
        return f"[parsed {path}]"


def chunk_text(text: str, max_chars: int = 500) -> list[str]:
    """Split into paragraph/sentence chunks bounded by ``max_chars``."""
    chunks: list[str] = []
    for block in text.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if len(block) <= max_chars:
            chunks.append(block)
            continue
        current = ""
        for sentence in _SENTENCE.split(block):
            if len(current) + len(sentence) + 1 > max_chars and current:
                chunks.append(current.strip())
                current = sentence
            else:
                current = f"{current} {sentence}".strip()
        if current:
            chunks.append(current.strip())
    return chunks


@dataclass
class DocumentPipeline:
    """Parse a document, chunk it, embed, and upsert into a vector store."""

    parser: DocParser = field(default_factory=InMemoryDocParser)
    embedder: object = field(default_factory=HashEmbedding)
    store: VectorStore = field(default_factory=InMemoryVectorStore)

    def ingest(self, path: str, source: str = "docling") -> int:
        text = self.parser.parse(path)
        chunks = chunk_text(text)
        for index, chunk in enumerate(chunks):
            self.store.upsert(
                EvidenceItem(
                    source=source,
                    kind="document",
                    ref=f"{path}#{index}",
                    snippet=chunk,
                )
            )
        return len(chunks)


def build_document_pipeline(provider: str = "memory") -> DocumentPipeline:
    if provider == "docling":
        from .backends import DoclingParser

        return DocumentPipeline(parser=DoclingParser())
    return DocumentPipeline()
