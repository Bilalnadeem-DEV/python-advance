
from openai import OpenAI

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# Select local model
MODEL = "llama3.2"

# Ask AI a question
response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "user", "content": "Explain Artificial Intelligence simply"}
    ]
)

# Print AI response
print(response.choices[0].message.content)
