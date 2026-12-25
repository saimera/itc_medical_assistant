from app.medical_rag.core.rrf import merge_with_rrf
from services.keywords_search import retrieve_bm25_chunks
from services.query_service import retrieve_chunks
from services.rerank import rerank_chunks

if __name__ == "__main__":
    query = input("Enter your question: ").strip()

    semantic = retrieve_chunks(query, top_k=10)
    keywords = retrieve_bm25_chunks(query, top_k=10)

    print("\n========== PINECONE ==========")
    for chunk in semantic:
        print(f"ID: {chunk['chunk_id']} | Score: {chunk['score']:.4f}")

    print("\n========== BM25 ==========")
    for chunk in keywords:
        print(f"ID: {chunk['chunk_id']} | Score: {chunk['bm25_score']:.4f}")

    # Combine both search rankings.
    combined = merge_with_rrf(semantic, keywords, top_k=10)

    print("\n========== RRF RESULTS ==========")
    for chunk in combined:
        print(f"\nID: {chunk['chunk_id']} | RRF Score: {chunk['rrf_score']:.4f}")
        print(f"Content: {chunk['content'][:150]}")

    # Rerank combined chunks using Jina.
    ranked_chunks = rerank_chunks(query, combined, top_n=5)

    print("\n========== JINA TOP 5 ==========")
    for rank, chunk in enumerate(ranked_chunks, start=1):
        print(f"\nRank: {rank}")
        print(f"ID: {chunk['chunk_id']}")
        print(f"RRF Score: {chunk['rrf_score']:.4f}")
        print(f"Jina Score: {chunk['rerank_score']:.4f}")
        print(f"Content: {chunk['content'][:150]}")