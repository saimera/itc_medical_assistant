import json
import os
from typing import Literal

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

from app.medical_rag.core.prompts.query_extract_metadata_system_prompt import (
    QUERY_METADATA_SYSTEM_PROMPT,
)

load_dotenv()


class QueryMetadata(BaseModel):
    cancer_type: str | None = None
    intent: Literal["pricing", "services", "reviews", "overview"] | None = None
    source_scope: Literal["itc_specific", "general"] | None = None


client = Groq(api_key=os.environ["GROQ_API_KEY"])

MODEL = "openai/gpt-oss-120b"


def extract_query_metadata(question: str) -> dict:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": QUERY_METADATA_SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    metadata = json.loads(response.choices[0].message.content or "{}")

    return QueryMetadata.model_validate(metadata).model_dump()