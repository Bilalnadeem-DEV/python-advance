"""
Easy grounded Q&A examples (LangChain prompt + Ollama through the OpenAI client)
================================================================================

Every example uses the same 3 steps:
    1. Write sources (the facts the model is allowed to use)
    2. Ask a question
    3. Print the answer

Install:  pip install openai langchain-core
Model:    ollama pull llama3.2
"""

from openai import OpenAI
from langchain_core.prompts import ChatPromptTemplate

# 1. Connect to Ollama running on our computer
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# 2. Select our downloaded model
model = "llama3.2"

# 3. Not found message
NOT_FOUND = "I couldn't find this in the provided sources."

# 4. One prompt we reuse in every example
prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Answer ONLY using the sources. "
     "Write the source ID like [S1] after your answer. "
     f'If the answer is not in the sources, reply exactly: "{NOT_FOUND}" '
     "Answer in one sentence."),
    ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
])

# LangChain calls a user message "human", but Ollama expects "user"
ROLE_MAP = {"system": "system", "human": "user", "ai": "assistant"}


# 5. Helper: fill the prompt, send it to Ollama, return the answer
def ask(sources, question):
    messages = prompt.format_messages(sources=sources, question=question)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": ROLE_MAP[msg.type], "content": msg.content}
            for msg in messages
        ],
        temperature=0
    )

    return response.choices[0].message.content


# ------------------------------------------------------------
# EXAMPLE 1: Cafe timings
# ------------------------------------------------------------
print("\n--- Example 1: Cafe ---")

sources = """
[S1] The cafe opens at 9 AM and closes at 11 PM.
[S2] A cup of tea costs PKR 150.
"""

print(ask(sources, "When does the cafe open?"))


# ------------------------------------------------------------
# EXAMPLE 2: Library rules
# ------------------------------------------------------------
print("\n--- Example 2: Library ---")

sources = """
[S1] Students can borrow 3 books at a time.
[S2] Books must be returned within 14 days.
"""

print(ask(sources, "How many books can I borrow?"))


# ------------------------------------------------------------
# EXAMPLE 3: Answer NOT in the sources
# The model should reply with the NOT_FOUND message.
# ------------------------------------------------------------
print("\n--- Example 3: Not found ---")

sources = """
[S1] The bus leaves at 7:30 AM.
[S2] The bus fare is PKR 100.
"""

print(ask(sources, "Does the bus have WiFi?"))


# ------------------------------------------------------------
# EXAMPLE 4: Ask several questions with a loop
# ------------------------------------------------------------
print("\n--- Example 4: Many questions ---")

sources = """
[S1] The gym opens at 6 AM.
[S2] Monthly membership costs PKR 4,000.
[S3] Towels are provided free of charge.
"""

questions = [
    "What time does the gym open?",
    "How much is the membership?",
    "Do I need to bring a towel?",
    "Is there a swimming pool?",
]

for q in questions:
    print("Q:", q)
    print("A:", ask(sources, q))
    print()


# ------------------------------------------------------------
# EXAMPLE 5: Ask your own question
# ------------------------------------------------------------
print("\n--- Example 5: Your turn ---")

sources = """
[S1] Python was created by Guido van Rossum.
[S2] Python was first released in 1991.
"""

question = input("Ask a question about Python: ")
print(ask(sources, question))


# ------------------------------------------------------------
# PRACTICE (easy)
# ------------------------------------------------------------
# 1. Example 1: ask "How much is a cup of tea?"
# 2. Example 2: add [S3] "Late returns cost PKR 20 per day." and ask about it.
# 3. Example 3: ask a question that IS in the sources. Does it answer now?
# 4. Example 4: add one more question to the list.
# 5. Write your own sources about your school, shop or city and ask 2 questions.
