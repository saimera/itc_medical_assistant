import re

from rank_bm25 import BM25Okapi
from sqlalchemy import select

from app.medical_rag.db.models.chunks import Chunk
from app.medical_rag.db.models.documents import Document
from app.medical_rag.db.session import SessionLocal


def tokenize(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def retrieve_bm25_chunks(
    query: str,
    top_k: int = 10,
    metadata: dict | None = None,
) -> list[dict]:

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    with SessionLocal() as session:
        # Load chunks and their documents from PostgreSQL.
        rows = session.execute(
            select(Chunk, Document)
            .join(Document, Chunk.document_id == Document.id)
        ).all()

        candidates = []

        for chunk, document in rows:
            chunk_metadata = {
                **(chunk.metadata_json or {}),
                **(document.metadata_json or {}),
            }

            # Skip chunks that do not match the metadata.
            if metadata and any(
                chunk_metadata.get(key) != metadata[key]
                for key in ("cancer_type", "source_scope")
                if metadata.get(key) is not None
            ):
                continue

            if not tokenize(chunk.content):
                continue

            candidates.append({
                "chunk_id": chunk.id,
                "content": chunk.content,
                "metadata": chunk_metadata,
                "source_url": document.source_url,
                "source_title": document.title,
            })

    if not candidates:
        return []

    # Convert chunk text into words for BM25.
    corpus = [tokenize(chunk["content"]) for chunk in candidates]

    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(query_tokens)

    # Keep chunks that share at least one word with the query.
    results = [
        {**chunk, "bm25_score": float(scores[i])}
        for i, chunk in enumerate(candidates)
        if set(query_tokens).intersection(corpus[i])
    ]

    # Return the top chunks by BM25 score.
    return sorted(
        results,
        key=lambda chunk: chunk["bm25_score"],
        reverse=True,
    )[:top_k]