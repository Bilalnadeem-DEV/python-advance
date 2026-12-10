from openai import OpenAI

# 1. Connect to Ollama running on our computer
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# 2. Select our downloaded model
model = "llama3.2"


# Zero shot prompt:
messages1 = [
    {
        "role": "system",
        "content": """
        Classify support tickets into appropriate categories.
        Determine the urgency as either high, medium, or low.

        Return JSON only with the following structure:
        {
            "category": "category_name",
            "urgency": "high/medium/low"
        }
        """
    },
    {
        "role": "user",
        "content": "I need help now"
    }
]

# One shot plompt
messages2 = [
  {"role": "system", "content": "Classify support tickets. Reply with JSON only."},
  # example 1
  {"role": "user",      "content": "My parcel hasn't arrived after 10 days."},
  {"role": "assistant", "content": '{"category": "delivery", "urgency": "high"}'},
  # example 2
  {"role": "user",      "content": "Can I change the colour of my order?"},
  {"role": "assistant", "content": '{"category": "order_change", "urgency": "low"}'},
  # example 3
  {"role": "user",      "content": "I was charged twice for one book!"},
  {"role": "assistant", "content": '{"category": "billing", "urgency": "high"}'},
  {"role": "user", "content": "I need help now"}
]


# 3. Send a question to the model
response = client.chat.completions.create(
    model=model,
    messages= messages2
    
)

# 4. Display the model's response
print(response.choices[0].message.content)

