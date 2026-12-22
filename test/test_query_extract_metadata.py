import json

from services.query_extract_metadata import extract_query_metadata

if __name__ == "__main__":
    question = input("Enter a question: ").strip()

    metadata = extract_query_metadata(question)

    print(f"\nOriginal question: {question}")
    print("Extracted metadata:")
    print(json.dumps(metadata, indent=2))