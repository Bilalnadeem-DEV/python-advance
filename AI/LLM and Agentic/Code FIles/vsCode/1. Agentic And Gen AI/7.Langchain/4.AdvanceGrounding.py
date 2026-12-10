"""
Grounded answer with structured output (Pydantic) + citation check
==================================================================

USE_REAL_MODEL = True  -> asks llama3.2 running in Ollama
USE_REAL_MODEL = False -> uses a scripted fake reply (no Ollama needed),
                          handy for testing the code path

Install:  pip install openai langchain-core pydantic
Model:    ollama pull llama3.2
"""

import json

from openai import OpenAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field, ValidationError

USE_REAL_MODEL = True

# 1. Connect to Ollama running on our computer
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# 2. Select our downloaded model
model = "llama3.2"

# 3. Not found message
NOT_FOUND = "I couldn't find this in the provided sources."


# --------------------------------------------------
# 4. Output schema
# --------------------------------------------------

class Citation(BaseModel):
    source_id: str = Field(description="Id of the source, e.g. S2")
    quote: str = Field(description="Exact sentence or phrase copied word for word from that source")


class GroundedAnswer(BaseModel):
    """An answer grounded in the provided sources."""
    answer: str = Field(description="The answer, with [id] citations after each fact")
    citations: list[Citation] = Field(description="Every source used, with an exact supporting quote")
    supported: bool = Field(description="False if the sources do not contain the answer")


# --------------------------------------------------
# 5. Sources and question
# --------------------------------------------------

DOCS = [
    {"id": "S1", "text": "Students who miss a final exam must submit a medical certificate "
                         "within 5 working days. A make-up exam is then scheduled by the department."},
    {"id": "S2", "text": "Late assignment submissions lose 10% of the marks per day."},
    {"id": "S3", "text": "Students must keep at least 75% attendance to sit the final exam."},
]

question = "I submitted my assignment 2 days late. How many marks will I lose?"


def format_sources(docs):
    text = ""
    for doc in docs:
        text += f"[{doc['id']}] {doc['text']}\n\n"
    return text


# --------------------------------------------------
# 6. Prompt
# --------------------------------------------------

grounded_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are the school's handbook assistant.\n\n"
     "Rules:\n"
     "1. Answer ONLY using the provided sources.\n"
     "2. Put an [id] citation after every fact, e.g. [S2].\n"
     "3. For every source you use, add a citation with an EXACT quote copied word for word.\n"
     f'4. If the sources do not contain the answer, set supported to false, citations to an empty list, '
     f'and answer to "{NOT_FOUND}"\n'
     "5. Do not guess or invent facts. Keep the answer within 3 sentences.\n"
     "6. Reply with JSON only, with the keys answer, citations, supported."),
    ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
])

# LangChain calls a user message "human", but Ollama expects "user"
ROLE_MAP = {"system": "system", "human": "user", "ai": "assistant"}


# --------------------------------------------------
# 7. Scripted reply (used when USE_REAL_MODEL = False)
# --------------------------------------------------

SCRIPTED_REPLY = json.dumps({
    "answer": "You lose 10% of the marks per day, so 20% if you are 2 days late [S2].",
    "citations": [{"source_id": "S2", "quote": "Late assignment submissions lose 10% of the marks per day"}],
    "supported": True,
})


# --------------------------------------------------
# 8. Ask the model and turn the reply into a GroundedAnswer
# --------------------------------------------------

def grounded_answer(question: str, docs: list[dict]) -> GroundedAnswer:
    messages = grounded_prompt.format_messages(
        sources=format_sources(docs),
        question=question
    )

    if USE_REAL_MODEL:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": ROLE_MAP[msg.type], "content": msg.content}
                for msg in messages
            ],
            temperature=0,
            # Ask Ollama to follow our Pydantic schema exactly
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "GroundedAnswer",
                    "schema": GroundedAnswer.model_json_schema(),
                },
            },
        )
        reply = response.choices[0].message.content
    else:
        reply = SCRIPTED_REPLY

    try:
        return GroundedAnswer.model_validate_json(reply)
    except ValidationError as e:
        raise ValueError(f"Model reply did not match the schema:\n{reply}\n\n{e}")


# --------------------------------------------------
# 9. Check the citations in Python
# --------------------------------------------------

def check_citations(ans: GroundedAnswer, docs: list[dict]) -> list[str]:
    """Return a list of problems. An empty list means every citation is real."""
    texts = {d["id"]: d["text"] for d in docs}
    problems = []

    if ans.supported and not ans.citations:
        problems.append("Marked supported but has no citations.")

    for c in ans.citations:
        if c.source_id not in texts:
            problems.append(f"{c.source_id}: source does not exist.")
        elif c.quote.strip().lower() not in texts[c.source_id].lower():
            problems.append(f"{c.source_id}: quote not found in source -> {c.quote!r}")
        if f"[{c.source_id}]" not in ans.answer:
            problems.append(f"{c.source_id}: cited in the list but not in the answer text.")

    return problems


# --------------------------------------------------
# 10. Run
# --------------------------------------------------

ans = grounded_answer(question, DOCS)
print(ans.model_dump_json(indent=2))

problems = check_citations(ans, DOCS)
if problems:
    print("\nCitation check: FAIL")
    for p in problems:
        print(" -", p)
    print("\nFinal:", NOT_FOUND)
else:
    print("\nCitation check: PASS")
    print("\nFinal:", ans.answer)
