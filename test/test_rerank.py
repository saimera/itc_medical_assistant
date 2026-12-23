from services.query_service import retrieve_chunks
from services.rerank import rerank_chunks

if __name__ == "__main__":
    query = input("Enter your question: ").strip()

    # Retrieve 10 chunks from Pinecone.
    chunks = retrieve_chunks(query, top_k=10)

    print("\n========== PINECONE RESULTS ==========")

    for i, chunk in enumerate(chunks, start=1):
        print(f"\nRank: {i}")
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Pinecone Score: {chunk['score']:.4f}")
        print(f"Content: {chunk['content']}")

    # Rerank the retrieved chunks using Jina.
    ranked_chunks = rerank_chunks(query, chunks, top_n=5)

    print("\n========== JINA RERANKED TOP 5 ==========")

    for i, chunk in enumerate(ranked_chunks, start=1):
        print(f"\nRank: {i}")
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Pinecone Score: {chunk['score']:.4f}")
        print(f"Jina Score: {chunk['rerank_score']:.4f}")
        print(f"Content: {chunk['content']}")