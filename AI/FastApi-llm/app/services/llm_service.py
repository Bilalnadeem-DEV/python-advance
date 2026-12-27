
from openai import OpenAI

from app.core.config import (
    MODEL,
    OLLAMA_BASE_URL,
    OLLAMA_API_KEY
)


# Connect to Ollama
client = OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key=OLLAMA_API_KEY,
    timeout=30,
    max_retries=0
)


# Ask local LLM
def ask_llm(question: str):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": question}
        ],
        temperature=0
    )

    return response.choices[0].message.content
