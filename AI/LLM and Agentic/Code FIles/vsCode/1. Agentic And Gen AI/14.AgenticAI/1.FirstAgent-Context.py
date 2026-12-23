# In your current implementation:
# - commands.txt stores previous user commands.
# - When the agent starts, those commands are loaded into messages.
# - The LLM receives those previous commands along with the new user input.
# There is one important distinction:
# Term	Meaning
# Context	Information provided to the LLM for the current response.
# Conversation History	Previous user messages and assistant responses.
# Memory	Information retained and reused across conversations.
# Agent Context	Information available to the agent to help it perform tasks.
# For your current code: I'd call it Persistent Conversation Context, because you're saving previous user messages and reloading them when the agent restarts.

# One limitation: your current code doesn't save assistant responses, only user commands.
# import json, re, os, time


from openai import OpenAI
import json, re, os, time

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

MEMORY_FILE = "1.FirstAgent-content.txt"

# Initial System Prompt
SYSTEM_PROMPT = """
You are a helpful AI assistant.
Answer questions clearly and accurately.
Keep your responses simple and easy to understand.
Maintain context from previous conversations.
"""


# Load previous conversation
def load_memory():

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    with open(MEMORY_FILE, "a+", encoding="utf-8") as file:
        file.seek(0)

        for line in file:
            if line.strip():
                messages.append(json.loads(line))

    return messages


# Save each message in memory
def save_memory(message):

    with open(MEMORY_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(message) + "\n")


# Simple Agent
def simple_agent():

    # Initialize memory
    messages = load_memory()

    while True:

        user_input = input("You: ")

        if user_input.lower() == "exit":
            break

        user_message = {
            "role": "user",
            "content": user_input
        }

        messages.append(user_message)
        save_memory(user_message)

        # Get LLM response
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )

        answer = response.choices[0].message.content

        assistant_message = {
            "role": "assistant",
            "content": answer
        }

        messages.append(assistant_message)
        save_memory(assistant_message)

        print("Agent:", answer)


# Run Agent
simple_agent()
