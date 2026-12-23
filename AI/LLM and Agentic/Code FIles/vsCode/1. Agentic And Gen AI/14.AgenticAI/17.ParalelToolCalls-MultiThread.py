
from openai import OpenAI
import json
from concurrent.futures import ThreadPoolExecutor

# ==========================================
# 1. Connect to Local Ollama
# ==========================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# ==========================================
# 2. Python Tool Functions
# ==========================================

def get_weather(city):
    # Demo weather data (not live weather)
    weather_data = {
        "Lahore": {
            "temperature": 22,
            "condition": "Cloudy",
            "humidity": 65
        },
        "Islamabad": {
            "temperature": 18,
            "condition": "Rainy",
            "humidity": 80
        }
    }

    return weather_data.get(city, {"error": "City not found"})


# ==========================================
# 3. Define Tools for the LLM
# ==========================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather information for a city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "Name of the city"
                    }
                },
                "required": ["city"]
            }
        }
    }
]


# ==========================================
# 4. Map Tool Names to Python Functions
# ==========================================

FUNCTIONS = {
    "get_weather": get_weather
}


# ==========================================
# 5. Agent Function
# ==========================================

def run_agent(user_prompt, tools, functions):

    # Conversation history
    messages = [
        {
            "role": "system",
            "content": """
            You are a helpful weather assistant.

            Use the available tools to answer weather questions.

            If the user asks to compare multiple cities,
            request the weather for ALL cities in the same response
            using separate tool calls whenever possible.

            After receiving the tool results, provide a clear
            natural-language comparison.
            """
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    # Allow a maximum of 5 LLM rounds
    MAX_ROUNDS = 5

    for round_number in range(MAX_ROUNDS):

        print(f"\n========== LLM CALL {round_number + 1} ==========")

        # Ask the LLM what to do
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            temperature=0
        )

        reply = response.choices[0].message

        # If no tools are requested, this is the final answer
        if not reply.tool_calls:
            print("\n========== FINAL ANSWER ==========")
            print(reply.content)
            return

        # Save the assistant's tool requests
        messages.append(reply.model_dump(exclude_none=True))

        # ==========================================
        # 6. Execute Multiple Tools in Parallel
        # ==========================================

        print("\nTool calls requested:", len(reply.tool_calls))

        with ThreadPoolExecutor(
            max_workers=len(reply.tool_calls)
        ) as executor:

            futures = []

            # Submit all requested tools without waiting
            for call in reply.tool_calls:

                function_name = call.function.name
                arguments = json.loads(call.function.arguments)

                print("Requested tool:", function_name)
                print("Arguments:", arguments)

                if function_name not in functions:
                    raise ValueError(
                        f"Unknown tool: {function_name}"
                    )

                # Start the Python function in a separate thread
                future = executor.submit(
                    functions[function_name],
                    **arguments
                )

                futures.append((call, future))

            # Collect results after submitting all tools
            for call, future in futures:

                try:
                    result = future.result()

                except Exception as error:
                    result = {"error": str(error)}

                print("\nTool result:", result)

                # Save each tool result in conversation history
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result)
                })

    print("\nAgent stopped: Maximum LLM rounds reached.")


# ==========================================
# 7. Run the Agent
# ==========================================

if __name__ == "__main__":

    run_agent(
        "Compare the weather in Lahore and Islamabad.",
        TOOLS,
        FUNCTIONS
    )
