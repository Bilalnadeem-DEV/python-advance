# **What just happened?**
# 1. The LLM saw two tools and the question.
# 2. It returned *tool calls* (not text) — e.g. `get_weather(city="Lahore")`.
# 3. **Our Python code** ran the functions — the LLM never runs code itself.
# 4. We sent the results back as `role: "tool"` messages.
# 5. The LLM then wrote the final answer.




# agent_loop.py  —  needs: pip install openai  +  Ollama with llama3.2
import json
from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

# ---------- helper 1: talk to the LLM, return a SIMPLE dict ----------
def chat(messages, tools=None):
    """Returns {"content": "...", "tool_calls": [{"id", "name", "arguments"}]}"""
    kwargs = dict(model=MODEL, messages=messages, temperature=0)
    if tools:
        kwargs["tools"] = tools
    msg = client.chat.completions.create(**kwargs).choices[0].message
    calls = []
    for tc in (msg.tool_calls or []):
        try:
            args = json.loads(tc.function.arguments or "{}")   # text -> Python dict
        except json.JSONDecodeError:
            args = {}
        calls.append({"id": tc.id, "name": tc.function.name, "arguments": args})
    return {"content": msg.content or "", "tool_calls": calls}

# ---------- helper 2: turn the reply back into a history message ----------
def assistant_message(reply):
    msg = {"role": "assistant", "content": reply["content"]}
    if reply["tool_calls"]:
        msg["tool_calls"] = [
            {"id": c["id"], "type": "function",
             "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
            for c in reply["tool_calls"]]
    return msg

# ---------- tools (from the previous cell) ----------
FAKE_WEATHER = {"lahore": "18°C, smoggy", "karachi": "27°C, humid", "islamabad": "12°C, clear"}

def get_weather(city: str) -> str:
    return FAKE_WEATHER.get(city.lower(), f"No data for {city}")

def calculator(expression: str) -> str:
    if not set(expression) <= set("0123456789+-*/(). "):
        return "Error: only numbers and + - * / ( ) are allowed"
    return str(eval(expression))

def tool_schema(name, description, properties):
    return {"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": properties, "required": list(properties)}}}

TOOLS = [
    tool_schema("get_weather", "Get the current weather for a city in Pakistan.",
                {"city": {"type": "string", "description": "City name, e.g. Lahore"}}),
    tool_schema("calculator", "Evaluate a basic arithmetic expression.",
                {"expression": {"type": "string", "description": "e.g. 125 * 4"}}),
]
FUNCTIONS = {"get_weather": get_weather, "calculator": calculator}

# ---------- Step 3 + 4: the agent loop (your code, unchanged) ----------
def run_agent(task, tools, functions, max_steps=5, verbose=True):
    messages = [
        {"role": "system", "content": "You are a helpful assistant. Use tools when they help. "
                                      "When you have everything, give a short final answer."},
        {"role": "user", "content": task},
    ]
    for step in range(1, max_steps + 1):
        reply = chat(messages, tools=tools)                 # the LLM DECIDES
        messages.append(assistant_message(reply))
        if not reply["tool_calls"]:                         # no tool needed -> finished
            if verbose: print(f"[step {step}] FINAL ANSWER: {reply['content']}")
            return reply["content"]
        for call in reply["tool_calls"]:                    # the program ACTS
            try:                                            # bad tool name/args -> tell the LLM, don't crash
                result = functions[call["name"]](**call["arguments"])
            except Exception as e:
                result = f"ERROR: {e}"
            if verbose: print(f"[step {step}] tool {call['name']}({call['arguments']}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": str(result)})  # OBSERVE
    return "Stopped: reached max_steps without a final answer."

if __name__ == "__main__":
    run_agent("What is the weather in Lahore, and what is 125 * 4?", TOOLS, FUNCTIONS)



# Here are questions to try with the weather + calculator agent, grouped by what each one shows students.

# 1. One tool

# "What's the weather in Karachi?"
# "What is 125 * 4?"
# "How hot is it in Islamabad right now?" (the agent has to understand "how hot" means weather)

# 2. Two tools in one question

# "What is the weather in Lahore, and what is 125 * 4?"
# "Compare the weather in Lahore and Karachi." (get_weather should be called twice)
# "Tell me the weather in all three cities: Lahore, Karachi and Islamabad."

# 3. No tool needed (the LLM should answer directly, with no tool calls)

# "Hello, who are you?"
# "What is the capital of Pakistan?"
# "Explain what an AI agent is in one sentence."

# 4. Using one result in the next step (good for showing more than one step)

# "If it's 18°C in Lahore, what is that temperature multiplied by 3?"
# "What is the temperature in Karachi plus the temperature in Islamabad?" (the agent needs both weather results before it can calculate)

# 5. Missing data (how the agent handles "No data")

# "What's the weather in Murree?"
# "What's the weather in London?"

# 6. Errors and safety (shows the safety checks in your code)

# "Calculate 2 to the power of 10." (the model may send 2^10 or 2**10; ^ is rejected by the allowlist)
# "Calculate hello + 5." (the calculator rejects letters, and the agent should explain)
# "What is 10 / 0?" (ZeroDivisionError becomes an ERROR: message instead of a crash)

# 7. Tricky wording (tests how the agent understands the question)

# "Should I take a jacket in Islamabad today?" (it has to check the weather, then reason from it)
# "Is Karachi warmer than Lahore?"
# "What's the weather like in Lahore tomorrow?" (the tool only gives current weather, so it should say so)

# Class activity: run the same question twice, once with max_steps=5 and once with max_steps=1, and ask students to explain from the printed steps why the second run stops without an answer.