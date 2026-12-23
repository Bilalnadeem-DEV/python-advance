
from openai import OpenAI
import json

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 1. Python tool functions

def get_weather(city):
    return f"Weather in {city}: 28°C and Sunny"


def send_email(to, subject, body):
    return f"Email sent to {to} with subject: {subject}"


# 2. Tools available to the LLM

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Send an email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "to": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["to", "subject", "body"]
            }
        }
    }
]


# 3. Connect tool names to Python functions

FUNCTIONS = {
    "get_weather": get_weather,
    "send_email": send_email
}


# 4. Identify sensitive tools

SENSITIVE_TOOLS = {"send_email"}


# 5. Ask human for approval

def gated_execute(name, args):

    if name in SENSITIVE_TOOLS:

        print("\nHuman Approval Required!")
        print("Tool:", name)
        print("Arguments:", args)

        decision = input("Approve? (yes/no): ").strip().lower()

        if decision != "yes":
            return "Action rejected by human."

    # Execute the Python function
    return FUNCTIONS[name](**args)


# 6. Agent function

def run_agent(prompt):

    messages = [
        {"role": "user", "content": prompt}
    ]

    while True:

        # Ask LLM to understand the request
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS
        )

        reply = response.choices[0].message

        # If no tool is needed, show final answer
        if not reply.tool_calls:
            print("\nFinal Answer:", reply.content)
            break

        # Save the LLM tool request
        messages.append(reply.model_dump(exclude_none=True))

        # Execute requested tools
        for call in reply.tool_calls:

            name = call.function.name
            args = json.loads(call.function.arguments)

            # Check human approval before execution
            result = gated_execute(name, args)

            print("Tool Result:", result)

            # Send tool result back to LLM
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result)
            })


# 7. Run the agent

run_agent("Send an email to john@example.com with subject Meeting and body See you tomorrow.")



# run_agent("Send an email to john@example.com with subject Meeting and body Let's meet tomorrow.")

# run_agent("Email emma@example.com about the project deadline.")

# run_agent("Send an email to manager@example.com with subject Leave Request and body I need leave tomorrow.")

# run_agent("Send a thank you email to customer@example.com.")

# run_agent("Email team@example.com with subject Urgent Update and body The deployment is complete.")