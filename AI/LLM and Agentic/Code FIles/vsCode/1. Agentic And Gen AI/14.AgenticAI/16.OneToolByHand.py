# LLM Call 1
# LLM receives the question.

# It decides to request the get_weather tool for Karachi and Lahore.

# Python executes the tools
# - get_weather("Karachi")
# - get_weather("Lahore")
# Results are added to conversation history.

# LLM Call 2
# LLM receives the tool results.

# It now has both weather results and generates a final answer.

# Final response
# Karachi: 28°C and Sunny.

# Lahore: 22°C and Cloudy.


from openai import OpenAI
import json

# 1. Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 2. Create a Python function (our tool)
def get_weather(city):
    # Demo weather data
    return f"The weather in {city} is 28°C and sunny."


# 3. Tell the LLM which tool is available
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the weather of a city",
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


# 4. Store Python functions in a dictionary
FUNCTIONS = {
    "get_weather": get_weather
}


# 5. Send messages to the LLM
def chat(messages, tools=None):

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools
    )

    return response.choices[0].message


# 6. Ask the LLM a question
messages = [
    {
        "role": "user",
        "content": "What's the weather in Karachi?"
    }
]

print("\n========== STEP 1: ASK LLM ==========")

reply = chat(messages, tools=TOOLS)

print("LLM content:", reply.content)
print("Tool calls:", reply.tool_calls)


# 7. Execute the function requested by the LLM
print("\n========== STEP 2: EXECUTE TOOL ==========")

if reply.tool_calls:

    call = reply.tool_calls[0]

    # Get the function name
    function_name = call.function.name

    # Get the arguments selected by the LLM
    arguments = json.loads(call.function.arguments)

    # Execute the Python function
    result = FUNCTIONS[function_name](**arguments)

    print("Function:", function_name)
    print("Arguments:", arguments)
    print("Result:", result)


    # 8. Save the LLM's tool request in conversation history
    messages.append(reply.model_dump(exclude_none=True))

    # Save the function's result
    messages.append({
        "role": "tool",
        "tool_call_id": call.id,
        "content": result
    })

    print("--------------------------------------------------------------- Message")
    print(messages)

    # 9. Ask the LLM again to generate the final answer
    print("\n========== STEP 3: SEND RESULT TO LLM ==========")

    final = chat(messages, tools=TOOLS)

    print("Final answer:", final.content)

else:
    print("LLM did not request a tool.")
    print("Answer:", reply.content)


# The llm will interpret that its next course of action is to convert the whole conversion into the natural language