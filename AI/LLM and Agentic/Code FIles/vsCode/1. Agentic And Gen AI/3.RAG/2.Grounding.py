from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"

DOCS = [
    {"id": "S1", "title": "Exam policy", "page": 3,
     "text": "Students who miss a final exam must submit a medical certificate within 5 working days. A make-up exam is then scheduled by the department."},

    {"id": "S2", "title": "Exam policy", "page": 4,
     "text": "Late assignment submissions lose 10% of the marks per day, up to a maximum of 3 days. After 3 days the assignment receives zero."},

    {"id": "S3", "title": "PY101 notes", "page": 12,
     "text": "A generator function uses yield to produce one value at a time, so memory use stays constant."},

    {"id": "S4", "title": "Library rules", "page": 1,
     "text": "The library is open from 8 am to 8 pm, Monday to Saturday."}
]



# Important
#  This is keyword-based retrieval, not semantic retrieval. 
# It matches words rather than understanding their meaning. 
# Also, words like the and is can produce irrelevant matches.

def retrieve(query):
    result = []

    for doc in DOCS:
        for word in query.split():
            if word.lower() in doc["text"].lower():
                result.append(doc)
                break
    return result

def grounding(query):
    docs = retrieve(query)

    if not docs:
        return "I don't have enough information in the documents."

    # Context is the relevant information we provide to the LLM so it can answer the question.

    context = ""
    for d in docs:
        context = context + d["text"] + "\n"

    # Send the context to Ollama

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system", "content": """
                Answer only using the provided context.
                Do not invent facts,
                If the information is missing, say you dont know.
                Include the source ID in your answer
                """
            },
            {
                "role": "user", "content": f"context: {context}, query: {query}"
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content


# 7. Test grounding
question = "What happens if a student misses a final exam?"

answer = grounding(question)

print("\nAnswer:")
print(answer)
