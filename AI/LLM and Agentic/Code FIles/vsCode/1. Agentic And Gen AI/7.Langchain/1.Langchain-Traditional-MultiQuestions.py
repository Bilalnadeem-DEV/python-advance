
from openai import OpenAI

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser


# =====================================================
# 1. CONNECT TO OLLAMA USING OPENAI CLIENT
# =====================================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# =====================================================
# 2. SELECT THE MODEL
# =====================================================

model = "llama3.2"


# =====================================================
# 3. DEFINE NOT-FOUND MESSAGE
# =====================================================

NOT_FOUND = "I could not find the source"


# =====================================================
# 4. DEFINE SYSTEM INSTRUCTIONS
# =====================================================

SYSTEM_RULES = f"""
You are the school's handbook assistant.

Rules:
1. Answer ONLY using the provided sources.
2. Cite every factual sentence using source IDs.
3. If information is missing, reply exactly: "{NOT_FOUND}"
4. Do not guess or invent facts.
5. Keep answers within 3 sentences.
"""


# =====================================================
# 5. PROVIDE SOURCE DOCUMENTS
# =====================================================

sources = """
[S1] Students who miss a final exam must submit a medical certificate within 5 working days.
A make-up exam is then scheduled by the department.

[S2] Late assignments lose 10% of marks per day.

[S3] Students must maintain at least 75% attendance
to be eligible for final examinations.

[S4] Students can apply for a scholarship through the
student affairs department.
"""


# =====================================================
# 6. DEFINE MULTIPLE QUESTIONS
# =====================================================

questions = [
    "What happens if a student misses a final exam?",

    "What is the penalty for late assignments?",

    "What is the minimum attendance requirement?",

    "How can students apply for a scholarship?",

    "What happens if a student misses a class?"
]


# =====================================================
# 7. CREATE LANGCHAIN PROMPT TEMPLATE
# =====================================================

grounded_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_RULES),
    ("human", "Sources:\n{sources}\n\nQuestion: {question}")
])


# =====================================================
# 8. CREATE FUNCTION TO CALL OLLAMA
# =====================================================

def call_ollamaLLM(prompt_value):

    # Extract LangChain message objects
    messages = prompt_value.to_messages()

    # Convert LangChain roles into API roles
    role_map = {
        "system": "system",
        "human": "user",
        "ai": "assistant"
    }

    # Send request to Ollama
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

    # Return generated answer
    return response.choices[0].message.content


# =====================================================
# 9. WRAP FUNCTION USING RUNNABLELAMBDA
# =====================================================

llm = RunnableLambda(call_ollamaLLM)


# =====================================================
# 10. CREATE OUTPUT PARSER
# =====================================================

parser = StrOutputParser()


# =====================================================
# 11. CREATE LANGCHAIN CHAIN
# =====================================================

chain = grounded_prompt | llm | parser


# =====================================================
# 12. PREPARE BATCH INPUTS
# =====================================================
# batch() expects a list of inputs.
# Each input must be a dictionary containing
# the variables required by the prompt.

batch_inputs = [
    {
        "sources": sources,
        "question": question
    }
    for question in questions
]


# =====================================================
# 13. EXECUTE THE CHAIN USING BATCH
# =====================================================
# batch() sends multiple inputs through the same chain.
# It returns a list of generated responses.
#
# Each response corresponds to its input question.

responses = chain.batch(batch_inputs)


# =====================================================
# 14. DISPLAY QUESTIONS AND ANSWERS
# =====================================================

for question, response in zip(questions, responses):
    print(f"\nQUESTION: {question}")
    print(f"ANSWER: {response}")
    print("-" * 60)