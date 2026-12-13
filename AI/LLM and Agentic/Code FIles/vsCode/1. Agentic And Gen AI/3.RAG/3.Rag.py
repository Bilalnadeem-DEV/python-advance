
from openai import OpenAI

# -----------------------------------------
# 1. CONNECT TO LOCAL OLLAMA
# -----------------------------------------

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# -----------------------------------------
# 2. AI FUNCTION
# -----------------------------------------

def ask_ai(system_prompt, user_prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()


# -----------------------------------------
# 3. QUESTION
# -----------------------------------------

question = "What is the monthly fee at Green Valley School, Lahore?"


# -----------------------------------------
# 4. WITHOUT RAG
# -----------------------------------------

print("\n" + "=" * 50)
print("WITHOUT RAG")
print("=" * 50)

answer_without_rag = ask_ai(
    "Answer the question using your existing knowledge. "
    "If you do not know, say that you do not know.",
    question
)

print(answer_without_rag)


# -----------------------------------------
# 5. WITH RAG
# -----------------------------------------

print("\n" + "=" * 50)
print("WITH RAG")
print("=" * 50)

# This is our retrieved information
source = """
[S1] Green Valley School monthly fee is PKR 8,000
(updated January 2026).
"""

answer_with_rag = ask_ai(
    """
    Answer ONLY using the provided source.
    Do not use outside knowledge.
    If the answer is not available in the source,
    reply exactly: Not found.

    Mention the source ID in your answer.
    """,
    "Source:\n" + source +
    "\n\nQuestion: " + question
)

print(answer_with_rag)


# -----------------------------------------
# 6. COMPARE BOTH ANSWERS
# -----------------------------------------

print("\n" + "=" * 50)
print("COMPARISON")
print("=" * 50)

print("\nWithout RAG:")
print(answer_without_rag)

print("\nWith RAG:")
print(answer_with_rag)


# -----------------------------------------
# 7. CHECK SOURCE CITATION
# -----------------------------------------

print("\n" + "=" * 50)
print("SOURCE VALIDATION")
print("=" * 50)

if "[S1]" in answer_with_rag:
    print("Citation found!")
else:
    print("Citation missing!")

if "PKR 8,000" in answer_with_rag:
    print("Correct fee found!")
else:
    print("Expected fee not found!")
