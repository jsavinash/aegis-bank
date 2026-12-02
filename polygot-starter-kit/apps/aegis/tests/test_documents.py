import pytest
from aegis.ai.backends import DoclingParser, InMemoryVectorStore
from aegis.ai.documents import DocumentPipeline, build_document_pipeline, chunk_text


class _FakeParser:
    def parse(self, path: str) -> str:
        return "First paragraph about mule networks.\n\nSecond paragraph about kyc documents."


def test_chunk_text_splits_paragraphs() -> None:
    chunks = chunk_text("a\n\nb\n\nc")
    assert chunks == ["a", "b", "c"]


def test_chunk_text_splits_long_block() -> None:
    text = "This is one sentence. " * 20
    chunks = chunk_text(text.strip(), max_chars=50)
    assert len(chunks) > 1
    assert all(len(c) <= 60 for c in chunks)


def test_pipeline_ingests_and_searchable() -> None:
    store = InMemoryVectorStore()
    pipeline = DocumentPipeline(parser=_FakeParser(), store=store)
    count = pipeline.ingest("doc.pdf")
    assert count == 2
    results = store.search("mule network", k=1)
    assert results and "mule" in results[0].snippet.lower()


def test_docling_parser_raises_offline() -> None:
    with pytest.raises(RuntimeError):
        DoclingParser().parse("x.pdf")


def test_build_document_pipeline_default() -> None:
    assert build_document_pipeline() is not None
