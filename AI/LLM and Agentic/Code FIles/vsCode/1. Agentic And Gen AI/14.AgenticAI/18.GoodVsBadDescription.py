
from openai import OpenAI
import json

# Connect to Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 1. Create tool schema
def tool_schema(name, description, properties):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties.keys())
            }
        }
    }


# 2. BAD schema
bad = tool_schema(
    "wx",
    "gets data",
    {"c": {"type": "string"}}
)

print("BAD SCHEMA")

f = bad["function"]
print("Name:", f["name"])
print("Parameters:", list(f["parameters"]["properties"]))
print("Description:", f["description"])


# 3. GOOD schema
good = tool_schema(
    "get_weather",
    "Get current weather for a city in Pakistan.",
    {
        "city": {
            "type": "string",
            "description": "City name, e.g. Lahore"
        }
    }
)

print("\nGOOD SCHEMA")

f = good["function"]
print("Name:", f["name"])
print("Parameters:", list(f["parameters"]["properties"]))
print("Description:", f["description"])


# 4. Python tool function
def get_weather(city):
    data = {
        "Lahore": "22°C, Cloudy",
        "Islamabad": "18°C, Rainy",
        "Karachi": "28°C, Sunny"
    }

    return data.get(city, "Weather not available")


# 5. Connect tool name with Python function
FUNCTIONS = {
    "get_weather": get_weather
}

TOOLS = [good]


# 6. User question
messages = [
    {
        "role": "user",
        "content": "What is the weather in Lahore?"
    }
]


# 7. Tool calling loop
while True:

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=TOOLS
    )

    reply = response.choices[0].message

    # If no tool is requested, show final answer
    if not reply.tool_calls:
        print("\nFINAL ANSWER:")
        print(reply.content)
        break

    # Save assistant's tool request
    messages.append(reply.model_dump(exclude_none=True))

    # Execute requested tools
    for call in reply.tool_calls:

        name = call.function.name
        args = json.loads(call.function.arguments)

        print("\nTool:", name)
        print("Arguments:", args)

        result = FUNCTIONS[name](**args)

        print("Tool Result:", result)

        # Send tool result back to LLM
        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": str(result)
        })
