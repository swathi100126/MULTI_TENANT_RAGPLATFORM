import os
from groq import Groq
from backend.config import GROQ_API_KEY


def generate_answer(question: str, context: str) -> str:

    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing in .env")

    client = Groq(api_key=GROQ_API_KEY)

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful document-based AI assistant. "
                    "Answer questions using only the provided context. "
                    "If the answer is not available in the context, "
                    "clearly say that you could not find the answer "
                    "in the uploaded documents."
                )
            },
            {
                "role": "user",
                "content": f"""
                Document context:
                {context}

                User question:
                {question}
                """
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content