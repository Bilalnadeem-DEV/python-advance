# This is a very basic agent that:
# 1. Accepts a user question.
# 2. Sends the question to the LLM.
# 3. Gets the response.
# 4. Displays the response.
# 5. Maintains conversation history.

import json, re, os, time
from openai import OpenAI

# Connect to Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# Simple Agent
def simple_agent():

    messages = [
        {
            "role": "system",
            "content": "You are a helpful AI assistant. Answer clearly and simply."
        }
    ]

    print("Simple AI Agent Started!")
    print("Type 'exit' to stop.\n")

    while True:

        # Get user input
        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("Agent stopped.")
            break

        # Add user message
        messages.append({
            "role": "user",
            "content": user_input
        })

        # Send request to LLM
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7
        )

        # Extract response
        assistant_response = response.choices[0].message.content

        # Add assistant response to history
        messages.append({
            "role": "assistant",
            "content": assistant_response
        })

        print("\nAgent:", assistant_response)
        print()


# Run Agent
simple_agent()
