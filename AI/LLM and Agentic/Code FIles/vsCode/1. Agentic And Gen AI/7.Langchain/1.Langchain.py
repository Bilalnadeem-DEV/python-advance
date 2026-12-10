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

# 4. System instructions
SYSTEM_RULES = f"""
You are the school's handbook assistant.

Rules:
1. Answer ONLY using the provided sources.
2. Cite every factual sentence using source IDs.
3. If information is missing, reply exactly: "{NOT_FOUND}"
4. Do not guess or invent facts.
5. Keep answers within 3 sentences.
"""

# 5. Create prompt template
grounded_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_RULES),
    ("human", "Sources:\n{sources}\n\nQuestion: {question}")
])

# 6. Provide sources
sources = """
[S1] Students who miss a final exam must submit a medical certificate within 5 working days.
A make-up exam is then scheduled by the department.

[S2] Late assignments lose 10% of marks per day.
"""

# 7. Ask question
question = "What happens if a student misses a final exam?"


# 8. Create prompt
messages = grounded_prompt.format_messages(
    sources=sources,
    question=question
)

# 9. Send prompt to Ollama

# LangChain gives a user message the type "human", 
# but the OpenAI-style API that Ollama exposes only accepts "system", "user" and "assistant". 

role_map = {"system": "system", "human": "user", "ai": "assistant"}

response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": role_map[msg.type], "content": msg.content}
        for msg in messages
    ],
    temperature=0
)

# 10. Print answer
print(response.choices[0].message.content)





# Fixx
# response = client.chat.completions.create(
#     model=model,
#     messages=[
#         {
#             "role": "system",
#             "content": SYSTEM_RULES
#         },
#         {
#             "role": "user",
#             "content": f"""
#             SOURCES:
#             {sources}

#             QUESTION:
#             {question}

#             Answer the question now.
#             """
#         }
#     ],
#     temperature=0
# )

# print(response.choices[0].message.content)

