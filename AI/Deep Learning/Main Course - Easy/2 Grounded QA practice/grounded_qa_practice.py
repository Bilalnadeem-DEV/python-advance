"""
Grounded Q&A practice with LangChain + Ollama
=============================================

Each example builds on the previous one. Run the whole file, or comment out
the examples you don't need in main() at the bottom.

Install:
    pip install langchain-core langchain-ollama
Make sure Ollama is running and the model is pulled:
    ollama pull llama3.2
"""

import json
import re

from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_ollama import ChatOllama

llm = ChatOllama(model="llama3.2", base_url="http://localhost:11434", temperature=0)

NOT_FOUND = "I couldn't find this in the provided sources."


def header(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


# ------------------------------------------------------------------
# EXAMPLE 1: Hospital visitor policy - answer found vs. not found
# Goal: see the model say NOT_FOUND when the sources don't cover it.
# ------------------------------------------------------------------

def example_1():
    header("EXAMPLE 1: Found vs. not found")

    system = f"""
You are the hospital's visitor-policy assistant.

Rules:
1. Answer ONLY using the provided sources.
2. Cite every factual sentence with its source ID, e.g. [S1].
3. If the answer is not in the sources, reply exactly: "{NOT_FOUND}"
4. Keep answers within 2 sentences.
"""
    prompt = ChatPromptTemplate.from_messages([
        ("system", system),
        ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
    ])
    chain = prompt | llm | StrOutputParser()

    sources = """
[S1] Visiting hours are 4 PM to 8 PM daily.
[S2] Only two visitors are allowed per patient at a time.
[S3] Children under 12 cannot visit the ICU.
"""

    for question in [
        "Can my 10-year-old visit my father in the ICU?",   # answerable
        "Is there free parking for visitors?",              # NOT in sources
    ]:
        answer = chain.invoke({"sources": sources, "question": question})
        print(f"\nQ: {question}\nA: {answer}")


# ------------------------------------------------------------------
# EXAMPLE 2: Shop return policy - many questions at once with .batch()
# Goal: run one chain over a list of inputs.
# ------------------------------------------------------------------

def example_2():
    header("EXAMPLE 2: Batch questions")

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You answer customer questions using ONLY the sources. "
         "Cite source IDs like [S1]. "
         f'If the answer is missing, reply exactly: "{NOT_FOUND}" '
         "Answer in one sentence."),
        ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
    ])
    chain = prompt | llm | StrOutputParser()

    sources = """
[S1] Items can be returned within 30 days with the original receipt.
[S2] Sale items are final and cannot be returned.
[S3] Refunds go back to the original payment method within 7 working days.
"""

    questions = [
        "How long do I have to return a shirt?",
        "Can I return something I bought on sale?",
        "How will I get my money back?",
        "Do you ship to Karachi?",
    ]

    answers = chain.batch([{"sources": sources, "question": q} for q in questions])
    for q, a in zip(questions, answers):
        print(f"\nQ: {q}\nA: {a}")


# ------------------------------------------------------------------
# EXAMPLE 3: Office leave policy - structured JSON output
# Goal: get {answer, citations, found} back as a Python dict.
# Note: literal braces in a template must be doubled: {{ and }}.
# ------------------------------------------------------------------

def example_3():
    header("EXAMPLE 3: JSON output with citations")

    system = """
You are the HR policy assistant. Use ONLY the provided sources.

Return valid JSON only, with exactly these keys:
{{
  "answer": string,
  "citations": list of source IDs like ["S1"],
  "found": true or false
}}

If the sources do not contain the answer, set "found" to false,
"citations" to [], and "answer" to "{not_found}".
"""
    prompt = ChatPromptTemplate.from_messages([
        ("system", system),
        ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
    ]).partial(not_found=NOT_FOUND)

    chain = prompt | llm | JsonOutputParser()

    sources = """
[S1] Employees get 20 days of annual leave per year.
[S2] Sick leave of more than 2 days needs a doctor's note.
[S3] Unused annual leave can carry over, up to a maximum of 5 days.
"""

    for question in [
        "How many leave days can I carry over to next year?",
        "Do we get a bonus in December?",
    ]:
        result = chain.invoke({"sources": sources, "question": question})
        print(f"\nQ: {question}")
        print(json.dumps(result, indent=2))


# ------------------------------------------------------------------
# EXAMPLE 4: Check citations in Python
# Goal: don't trust the model; verify every cited ID really exists.
# ------------------------------------------------------------------

def find_citations(text):
    return set(re.findall(r"\[(S\d+)\]", text))


def example_4():
    header("EXAMPLE 4: Verify citations in code")

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Answer using ONLY the sources. Cite every sentence with [S#]. "
         f'If not found, reply exactly: "{NOT_FOUND}"'),
        ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
    ])
    chain = prompt | llm | StrOutputParser()

    sources = """
[S1] The library opens at 8 AM and closes at 10 PM on weekdays.
[S2] On Saturdays the library closes at 5 PM.
[S3] The library is closed on Sundays.
"""
    valid_ids = find_citations(sources)

    question = "When can I use the library on the weekend?"
    answer = chain.invoke({"sources": sources, "question": question})
    print(f"\nQ: {question}\nA: {answer}")

    if answer.strip() == NOT_FOUND:
        print("Check: model said not found.")
        return

    cited = find_citations(answer)
    fake = cited - valid_ids
    if not cited:
        print("Check: FAIL - no citations at all.")
    elif fake:
        print(f"Check: FAIL - cites sources that don't exist: {sorted(fake)}")
    else:
        print(f"Check: PASS - cited {sorted(cited)}")


# ------------------------------------------------------------------
# EXAMPLE 5: Mini retrieval (RAG without a vector database)
# Goal: pick only the most relevant sources before asking the model.
# ------------------------------------------------------------------

KNOWLEDGE_BASE = {
    "S1": "The school bus leaves the main gate at 7:15 AM.",
    "S2": "Uniform must be worn Monday to Thursday; Friday is casual dress.",
    "S3": "Mobile phones must be switched off during class.",
    "S4": "The canteen serves lunch from 12:30 PM to 1:30 PM.",
    "S5": "Parents can meet teachers every first Saturday of the month.",
    "S6": "Students absent for 3 days in a row need a note from parents.",
}

STOP_WORDS = {"the", "a", "an", "is", "are", "do", "does", "can", "i", "my",
              "to", "of", "on", "in", "what", "when", "how", "for", "be"}


def tokenize(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOP_WORDS}


def retrieve(question, k=2):
    q_words = tokenize(question)
    scored = [(len(q_words & tokenize(text)), sid, text)
              for sid, text in KNOWLEDGE_BASE.items()]
    scored = [s for s in scored if s[0] > 0]
    scored.sort(reverse=True)
    return "\n".join(f"[{sid}] {text}" for _, sid, text in scored[:k])


def example_5():
    header("EXAMPLE 5: Retrieve, then answer")

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Answer using ONLY the sources. Cite with [S#]. "
         f'If the sources are empty or don\'t answer it, reply exactly: "{NOT_FOUND}"'),
        ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
    ])
    chain = prompt | llm | StrOutputParser()

    for question in [
        "What time does the bus leave?",
        "Can students wear casual clothes on Friday?",
        "Is there a swimming pool?",
    ]:
        sources = retrieve(question)
        print(f"\nQ: {question}")
        print(f"Retrieved:\n{sources or '(nothing)'}")
        print("A:", chain.invoke({"sources": sources or "(none)", "question": question}))


# ------------------------------------------------------------------
# EXAMPLE 6: Follow-up questions with chat history
# Goal: "What about Saturday?" only makes sense with the earlier turn.
# ------------------------------------------------------------------

def example_6():
    header("EXAMPLE 6: Chat history")

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a gym assistant. Answer using ONLY these sources, cite [S#]. "
         f'If not found, reply exactly: "{NOT_FOUND}"\n\nSources:\n{{sources}}'),
        MessagesPlaceholder("history"),
        ("human", "{question}"),
    ])
    chain = prompt | llm | StrOutputParser()

    sources = """
[S1] The gym is open 6 AM to 11 PM on weekdays.
[S2] On Saturday and Sunday the gym is open 8 AM to 6 PM.
[S3] Personal training costs PKR 3,000 per session.
"""

    history = []
    for question in [
        "What are the weekday timings?",
        "What about Saturday?",
        "And how much is a trainer?",
    ]:
        answer = chain.invoke({"sources": sources, "history": history, "question": question})
        print(f"\nQ: {question}\nA: {answer}")
        history += [HumanMessage(question), AIMessage(answer)]


# ------------------------------------------------------------------
# EXAMPLE 7: Answer, then self-check with a second chain
# Goal: a checker chain decides if the answer is supported; if not,
# fall back to NOT_FOUND instead of showing a made-up answer.
# ------------------------------------------------------------------

def example_7():
    header("EXAMPLE 7: Answer + grounding check")

    answer_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Answer using ONLY the sources, cite [S#], max 2 sentences. "
         f'If not found, reply exactly: "{NOT_FOUND}"'),
        ("human", "Sources:\n{sources}\n\nQuestion: {question}"),
    ])
    check_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You check whether an answer is fully supported by the sources. "
         "Reply exactly SUPPORTED or UNSUPPORTED. Nothing else."),
        ("human", "Sources:\n{sources}\n\nAnswer:\n{answer}"),
    ])

    answer_chain = answer_prompt | llm | StrOutputParser()
    check_chain = check_prompt | llm | StrOutputParser()

    sources = """
[S1] The internet package costs PKR 2,500 per month for 20 Mbps.
[S2] Installation is free for new customers in Lahore.
"""

    for question in [
        "Is installation free in Lahore?",
        "Is installation free in Islamabad?",   # tempting to guess
    ]:
        answer = answer_chain.invoke({"sources": sources, "question": question})
        verdict = check_chain.invoke({"sources": sources, "answer": answer}).strip().upper()
        final = answer if verdict == "SUPPORTED" or answer.strip() == NOT_FOUND else NOT_FOUND
        print(f"\nQ: {question}\nDraft: {answer}\nCheck: {verdict}\nFinal: {final}")


# ------------------------------------------------------------------
# PRACTICE EXERCISES (try these yourself)
# ------------------------------------------------------------------
#
# 1. Example 1: add a question that is only PARTLY answered by the sources
#    (e.g. "What are visiting hours and is food allowed?"). What does the
#    model do? Change the rules so it answers the known part and says the
#    rest is not in the sources.
#
# 2. Example 2: add a source [S4] that conflicts with [S1] (e.g. "returns
#    within 14 days"). Add a rule telling the model to mention conflicts.
#
# 3. Example 3: add a "confidence" key ("high"/"low") to the JSON and
#    print a warning in Python when it is "low".
#
# 4. Example 4: also FAIL the check if the answer is longer than 3 sentences
#    (count them in Python).
#
# 5. Example 5: change retrieve() to return k=1 and k=4. Which questions get
#    worse? Then add 5 more facts to KNOWLEDGE_BASE about exam rules.
#
# 6. Example 6: keep only the last 2 turns of history (history[-4:]).
#    Does the third question still work?
#
# 7. Example 7: if the check says UNSUPPORTED, retry once with a <fix> note
#    that includes the checker's verdict, like the support pipeline did.
#
# 8. Build your own: write 5 sources for your own topic (a course syllabus,
#    a product FAQ, a bank's account rules) and reuse any example above.
# ------------------------------------------------------------------


def main():
    example_1()
    example_2()
    example_3()
    example_4()
    example_5()
    example_6()
    example_7()


if __name__ == "__main__":
    main()
