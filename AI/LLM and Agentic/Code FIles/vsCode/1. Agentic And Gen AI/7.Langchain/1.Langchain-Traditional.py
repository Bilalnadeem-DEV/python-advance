from openai import OpenAI

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser



client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

model = "llama3.2"

NOT_FOUND = "I could not find the source"

SYSTEM_RULES = f"""
You are the school's handbook assistant.

Rules:
1. Answer ONLY using the provided sources.
2. Cite every factual sentence using source IDs.
3. If information is missing, reply exactly: "{NOT_FOUND}"
4. Do not guess or invent facts.
5. Keep answers within 3 sentences.
"""

sources = """
[S1] Students who miss a final exam must submit a medical certificate within 5 working days.
A make-up exam is then scheduled by the department.

[S2] Late assignments lose 10% of marks per day.
"""

question = "What happens if a student misses a final exam?"


grounded_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_RULES),
    ("human", "Sources:\n{sources}\n\nQuestion: {question}")
])


def call_ollamaLLM(messages):

    messages = messages.to_messages()

    role_map = {"system": "system", "human": "user", "ai": "assistant"}
    
    response = client.chat.completions.create(
    model=model,
    messages=[
        {
            "role": role_map[msg.type],
            "content": msg.content
        }
        for msg in messages
    ],
    temperature=0
    )

    return response.choices[0].message.content


llm = RunnableLambda(call_ollamaLLM)
parser = StrOutputParser()



chain = grounded_prompt | llm | parser

response = chain.invoke({
    "sources": sources,
    "question": question
})

print(response)