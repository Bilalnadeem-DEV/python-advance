
import time
import logging

from typing import Literal
from pydantic import BaseModel, ValidationError
from openai import OpenAI, RateLimitError, APITimeoutError


# 1. Connect to local Ollama

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 2. Define the expected JSON structure

class Ticket(BaseModel):
    category: Literal["delivery", "billing", "order_change", "other"]
    urgency: Literal["low", "medium", "high"]
    order_id: int | None


# 3. Tell the LLM what to extract

EXTRACT_PROMPT = """
Extract customer ticket information.

Return JSON with:
- category: delivery, billing, order_change, other
- urgency: low, medium, high
- order_id: number or null

Return JSON only.
"""


# 4. Function to call the LLM

def llm_call(messages, model=None):

    response = client.chat.completions.create(
        model=model or MODEL,
        messages=messages,
        response_format={"type": "json_object"},
        timeout=30
    )

    return response.choices[0].message.content


# 5. Main extraction function with retries

def extract(text, max_attempts=3, call=llm_call):

    messages = [
        {"role": "system", "content": EXTRACT_PROMPT},
        {"role": "user", "content": text}
    ]

    for attempt in range(max_attempts):

        print(f"\nAttempt {attempt + 1}")

        # Call the LLM
        try:
            raw = call(messages)

        except (RateLimitError, APITimeoutError) as e:

            print("LLM request failed:", e)

            if attempt < max_attempts - 1:
                time.sleep(2 ** attempt)
                continue

            return None

        # Validate the JSON
        try:

            result = Ticket.model_validate_json(raw)

            print("Valid JSON received!")
            return result

        except ValidationError as e:

            print("Invalid JSON data!")

            # Send errors back to the LLM
            messages.append({
                "role": "assistant",
                "content": raw
            })

            messages.append({
                "role": "user",
                "content": "Fix these errors and return only valid JSON:\n" + str(e)
            })

    # All attempts failed
    print("\nAll attempts failed!")
    return None


# 6. Fake LLM for offline testing

replies = iter([

    # First response: Incorrect
    '{"category": "shipping", "urgency": "urgent", "order_id": "#1042}',

    # Second response: Correct
    '{"category": "delivery", "urgency": "high", "order_id": 1042}'

])


def fake_call(messages):

    return next(replies)


# 7. Run the test

result = extract(
    text="My order 1042 is very late!",
    call=fake_call
)


# 8. Display final result

print("\n========== FINAL RESULT ==========")

if result is not None:

    print("Category:", result.category)
    print("Urgency:", result.urgency)
    print("Order ID:", result.order_id)

else:

    print("Could not extract ticket information.")
    print("Please process this ticket manually.")
