
from openai import OpenAI
import json

# 1. Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# 2. Select your LLM
MODEL = "llama3.2"

# 3. Input email
email = "Hi, order 1042 never arrived and it's been two weeks. Please help!"


messageBasic = [
        {
            "role": "system",
            "content": """
            Extract information from the customer email.
            Put the complete email string and send it back in the key "mainEmail".

            Return valid JSON with these keys:
        
            - order_id: integer
            - issue: string
            - mainEmail: string
            """
        },
        {
            "role": "user",
            "content": email
        }
    ]

messageAdvance = [
        {
            "role": "system",
            "content": """
            Extract information from the customer email.

            Return valid JSON with exactly these keys:

            {
                "order_id": 1042,
                "issue": "Order not delivered after two weeks",
                "mainEmail": "Complete original customer email"
            }

            Instructions:
            - Extract order_id as an integer.
            - Extract issue as a short description.
            - Copy the complete original customer email into mainEmail.
            - Preserve the original email wording exactly.
            - Do not summarize or modify mainEmail.
            - Return JSON only.
            """
        },
        {
            "role": "user",
            "content": email
        }
    ]


# 4. Send request to Ollama
resp = client.chat.completions.create(
    model=MODEL,
    response_format={"type": "json_object"},
    messages= messageAdvance
)

# 5. Extract model response
content = resp.choices[0].message.content

# 6. Parse JSON
data = json.loads(content)

# 7. Validate keys and types
# assert isinstance(data.get("order_id"), int), "order_id must be an integer"
# assert isinstance(data.get("issue"), str), "issue must be a string"

# 8. Display results
# print("Extracted Data:", data)
# print("Order ID:", data["order_id"])
# print("Issue:", data["issue"])
# print("Order ID Type:", type(data["order_id"]).__name__)
print("Raw Response: ", data)


