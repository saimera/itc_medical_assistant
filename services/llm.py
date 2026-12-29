import os

from dotenv import load_dotenv
from groq import Groq

from app.medical_rag.core.prompts.query_answer_system_prompt import SYSTEM_PROMPT
from services.query_service import retrieve_chunks
from services.api_usage import record_api_usage

load_dotenv()
client = Groq(api_key=os.environ["GROQ_API_KEY"])

MODEL = "openai/gpt-oss-120b"


def generate_answer(query: str, chunks: list[dict], request_id: int | None = None,) -> str:
    if not chunks:
        return "I don't know. I didn't find any relevant information."

    context = "\n\n".join(
        f"Context {index}:\n{chunk['content']}\n"
        f"Source: {chunk.get('source_title', 'Unknown')} — {chunk['source_url']}"
        for index, chunk in enumerate(chunks, start=1)
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": f"Question: {query}\n\nContext:\n{context}",
            },
        ],
    )

    # Record token usage returned by Groq.
    if request_id is not None:
        usage = response.usage

        record_api_usage(
            request_id=request_id,
            provider="groq",
            operation="answer_generation",
            input_tokens=usage.prompt_tokens if usage else None,
            output_tokens=usage.completion_tokens if usage else None,
        )

    return response.choices[0].message.content or ""


if __name__ == "__main__":
    question = "What is ITC Immunity Therapy Center’s success rate for pancreatic cancer?"
    chunks = retrieve_chunks(question)
    print(generate_answer(question, chunks))