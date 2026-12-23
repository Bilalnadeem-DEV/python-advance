
from openai import OpenAI
import json, re, os, time

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

MEMORY_FILE = "2.StudyAgent-content.txt"

SYSTEM_PROMPT = """
You are a Personal Study Assistant.

Your responsibilities:
1. Help students understand programming concepts.
2. Explain difficult topics in simple language.
3. Give Python code examples when required.
4. Ask questions to test student understanding.
5. Remember the context of previous discussions.

Always behave like a friendly university instructor.
"""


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


def save_memory(message):

    with open(MEMORY_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(message) + "\n")


def study_agent():

    messages = load_memory()

    print("Study Agent Started!")
    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("Student: ")

        if user_input.lower() == "exit":
            break

        user_message = {
            "role": "user",
            "content": user_input
        }

        messages.append(user_message)
        save_memory(user_message)

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7
        )

        answer = response.choices[0].message.content

        assistant_message = {
            "role": "assistant",
            "content": answer
        }

        messages.append(assistant_message)
        save_memory(assistant_message)

        print("\nStudy Assistant:", answer, "\n")


study_agent()
