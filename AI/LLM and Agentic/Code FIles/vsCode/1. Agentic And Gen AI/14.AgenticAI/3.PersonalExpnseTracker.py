
from openai import OpenAI
import json, re, os, time

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

MEMORY_FILE = "3.ExpenseAgent-content.txt"

SYSTEM_PROMPT = """
You are a Personal Expense Tracker Assistant.

Your responsibilities:
1. Help users understand their expenses.
2. Categorize expenses into Food, Transport, Shopping, Bills and Other.
3. Calculate totals when expense information is provided.
4. Answer questions about spending.
5. Maintain context from previous conversations.

Always provide clear and simple answers.
Use PKR as the default currency.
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


def expense_agent():

    messages = load_memory()

    print("Expense Agent Started!")
    print("Type 'exit' to stop.\n")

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

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.3
        )

        answer = response.choices[0].message.content

        assistant_message = {
            "role": "assistant",
            "content": answer
        }

        messages.append(assistant_message)
        save_memory(assistant_message)

        print("\nExpense Agent:", answer, "\n")


expense_agent()



# sample questions:

# 1. Recording expenses
# - I spent 1,500 PKR on lunch today.
# - I paid 800 PKR for petrol.
# - I bought shoes for 5,000 PKR.
# - I paid 3,000 PKR for electricity.
# - I spent 500 PKR on coffee.
# 2. Expense analysis
# - What is my total spending?
# - How much have I spent on food?
# - What is my highest expense?
# - Which category has the most expenses?
# - How much have I spent on transportation?
# 3. Context and memory testing
# These questions are particularly useful for testing your agent's memory.
# - What was my first recorded expense?
# - How much did I spend on lunch?
# - Do you remember how much I paid for petrol?
# - What were my last three expenses?
# - Which items did I purchase?
# - What is the total of my food and transport expenses?
# 4. Reasoning and recommendations
# - Which category should I reduce my spending on?
# - Am I spending too much on food?
# - If I spend another 2,000 PKR, what will my total become?
# - Suggest ways to reduce my monthly expenses.
# - If my monthly budget is 30,000 PKR, how much is remaining?