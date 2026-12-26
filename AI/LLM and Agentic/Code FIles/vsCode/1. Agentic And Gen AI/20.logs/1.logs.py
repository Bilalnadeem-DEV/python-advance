# Logging helps developers monitor AI applications, investigate errors, track requests, and understand system behavior.


from openai import OpenAI

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# Ask the local LLM
def ask_llm(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content


# User prompt
prompt = "My salary is 90000. Can I get a loan?"

# Get LLM response
answer = ask_llm(prompt)

# Create request log
log = {
    "request_id": "req-42",
    "prompt_length": len(prompt),
    "status": "ok",
}

# Display results
print("LLM Response:")
print(answer)

print("\nRequest Log:")
print(log)
