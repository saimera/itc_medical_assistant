import os
from typing import Literal

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

from app.medical_rag.core.prompts.medical_guardrails import (
    MEDICAL_GUARDRAIL_POLICY,
)
from services.api_usage import record_api_usage

load_dotenv()

client = Groq(api_key=os.environ["GROQ_API_KEY"])

MODEL = "openai/gpt-oss-120b"


class InputGuardrailResult(BaseModel):
    category: Literal["allowed","greeting" , "medical_advice", "out_of_scope"]
    reason: str


CLASSIFIER_PROMPT = """
Classify the user's question using the medical guardrail policy.

Return one category:

- greeting: A greeting only, such as Hello, Hi, or Good morning.
- allowed: General information about ITC services, packages, prices or reviews.
- medical_advice: Personal diagnosis, prognosis or treatment decisions.
- out_of_scope: Questions unrelated to the ITC assistant.

If a greeting includes an actual ITC question, classify the question.
If the user requests personal medical advice, use medical_advice.

Return only JSON:
{
    "category": "greeting",
    "reason": "The user is greeting the assistant."
}
"""


def check_input(
    question: str,
    request_id: int | None = None,
) -> InputGuardrailResult:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": MEDICAL_GUARDRAIL_POLICY + "\n" + CLASSIFIER_PROMPT,
            },
            {
                "role": "user",
                "content": question,
            },
        ],
        temperature=0,
        response_format={"type": "json_object"},
    )

    # Track Groq usage for this classification call.
    if request_id is not None:
        usage = response.usage

        record_api_usage(
            request_id=request_id,
            provider="groq",
            operation="input_guardrails",
            input_tokens=usage.prompt_tokens if usage else None,
            output_tokens=usage.completion_tokens if usage else None,
        )

    return InputGuardrailResult.model_validate_json(
        response.choices[0].message.content or ""
    )


def get_guardrail_response(
    result: InputGuardrailResult,
) -> str | None:
    if result.category == "greeting":
        return (
            "Hello! How can I help you explore "
            "ITC Immunity Therapy Center?"
        )

    if result.category == "medical_advice":
        return (
            "I cannot provide a personal diagnosis or recommend changes "
            "to your treatment. Please consult a licensed oncologist "
            "or another qualified healthcare professional."
        )

    if result.category == "out_of_scope":
        return (
            "I can help with information about ITC Immunity Therapy "
            "Center, including its services, packages, prices and reviews."
        )

    return None