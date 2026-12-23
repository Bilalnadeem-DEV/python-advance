
from openai import OpenAI
import json

# 1. Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 2. Python functions

def get_weather(city):
    return f"Weather in {city}: 28°C and Sunny"


def send_email(to, subject, body):
    return f"Email sent to {to}. Subject: {subject}"


# 3. All available Python functions

ALL_FUNCTIONS = {
    "get_weather": get_weather,
    "send_email": send_email
}


# 4. Create tool schema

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


# 5. Weather tool
WEATHER_TOOL = tool_schema(
    "get_weather",
    "Get weather information for a city.",
    {
        "city": {"type": "string"}
    }
)


# 6. Email tool
EMAIL_TOOL = tool_schema(
    "send_email",
    "Send an email to someone.",
    {
        "to": {"type": "string"},
        "subject": {"type": "string"},
        "body": {"type": "string"}
    }
)


# 7. Tools available to the LLM
TOOLS = [WEATHER_TOOL, EMAIL_TOOL]


# 8. Identify sensitive tools
SENSITIVE_TOOLS = {"send_email"}


# 9. Human approval checkpoint
def gated_execute(name, args, functions):

    if name in SENSITIVE_TOOLS:

        print("\nHuman Approval Required!")
        print("Tool:", name)
        print("Arguments:", args)

        decision = input("Approve? (yes/no): ").strip().lower()

        if decision != "yes":
            return "Action rejected by human."

    # Execute the Python function
    return functions[name](**args)


# 10. Create gated functions
gated_functions = {}

for name in ALL_FUNCTIONS:
    gated_functions[name] = (
        lambda **args: gated_execute(
            name, args, ALL_FUNCTIONS
        )
    )


# 11. Run the agent
def run_agent(prompt, tools, functions):

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Use tools to complete requests. For email requests, use the send_email tool. Do not claim an email was sent if it was rejected."
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    for step in range(5):

        # Ask LLM to decide which tool to use
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools
        )

        reply = response.choices[0].message

        # If no tool is needed, show final answer
        if not reply.tool_calls:
            print("\nFinal Answer:", reply.content)
            return

        # Save LLM tool request
        messages.append(reply.model_dump(exclude_none=True))

        # Execute requested tools
        for call in reply.tool_calls:

            name = call.function.name
            args = json.loads(call.function.arguments)

            print("\nTool Requested:", name)

            # Execute through the approval checkpoint
            result = functions[name](**args)

            print("Tool Result:", result)

            # Send tool result back to LLM
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result)
            })

    print("Maximum steps reached.")


# 12. Run the agent
run_agent(
    "Send an email to john@example.com saying class is confirmed for tomorrow.",
    TOOLS,
    gated_functions
)
