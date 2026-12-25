def merge_with_rrf(
    semantic_chunks: list[dict],
    keyword_chunks: list[dict],
    top_k: int = 10,
    k: int = 60,
) -> list[dict]:

    chunks_by_id = {}
    rrf_scores = {}

    for chunks in (semantic_chunks, keyword_chunks):
        for rank, chunk in enumerate(chunks, start=1):
            chunk_id = chunk["chunk_id"]

            chunks_by_id.setdefault(chunk_id, {}).update(chunk)

            # Add the contribution from each search ranking.
            rrf_scores[chunk_id] = (
                rrf_scores.get(chunk_id, 0) + 1 / (k + rank)
            )

    results = [
        {**chunk, "rrf_score": rrf_scores[chunk_id]}
        for chunk_id, chunk in chunks_by_id.items()
    ]

    return sorted(
        results,
        key=lambda chunk: chunk["rrf_score"],
        reverse=True,
    )[:top_k]

