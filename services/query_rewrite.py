import os

from dotenv import load_dotenv
from groq import Groq

from app.medical_rag.core.prompts.query_rewrite_system_prompt import REWRITE_SYSTEM_PROMPT

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])
MODEL = "openai/gpt-oss-120b"


def rewrite_search_query(question: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": REWRITE_SYSTEM_PROMPT,
            },
            {"role": "user", "content": question},
        ],
        temperature=0,
    )

    return response.choices[0].message.content.strip()

