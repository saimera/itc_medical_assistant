from services.keywords_search import retrieve_bm25_chunks

if __name__ == "__main__":
    query = input("Enter your question: ").strip()

    chunks = retrieve_bm25_chunks(query, top_k=10)

    print("\n========== BM25 RESULTS ==========")
    print(f"Total chunks retrieved: {len(chunks)}")

    for i, chunk in enumerate(chunks, start=1):
        print(f"\nRank: {i}")
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"BM25 Score: {chunk['bm25_score']:.4f}")
        print(f"Content: {chunk['content']}")
        print(f"Source: {chunk['source_url']}")
        print("-" * 50)