# Think of a **library**:
# 1. **Ingestion**: new books arrive.
# 2. **Indexing**: the librarian puts them on shelves with labels.
# 3. **Retrieval**: you ask, and the librarian brings the 2 best books.
# 4. **Generation**: you read them and write your answer.

# Below is the whole pipeline in a few lines. We will improve each step in the next sections.


from openai import OpenAI

# -----------------------------------------
# CONNECT TO LOCAL OLLAMA
# -----------------------------------------

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# -----------------------------------------
# STEP 1: INGESTION
# Store our documents
# -----------------------------------------

documents = [
    "The library opens at 8 AM.",
    "The canteen serves lunch at 1 PM.",
    "The bus leaves at 7:30 AM.",
]


# -----------------------------------------
# STEP 2: INDEXING
# Give every document an ID
# -----------------------------------------

index = {}

for i, doc in enumerate(documents):
    index[i] = doc

print("INDEX:")
print(index)


# -----------------------------------------
# STEP 3: RETRIEVAL
# Find the document with the most
# matching words
# -----------------------------------------

def retrieve(question):

    best_id = None
    best_score = 0

    question_words = set(question.lower().split())

    for doc_id, text in index.items():

        document_words = set(text.lower().split())

        score = len(question_words & document_words)

        if score > best_score:
            best_id = doc_id
            best_score = score

    if best_id is None:
        return ""

    return index[best_id]


# Ask a question
question = "When does the bus leave?"

found = retrieve(question)

print("\nRETRIEVED DOCUMENT:")
print(found)


# -----------------------------------------
# STEP 4: GENERATION
# Send retrieved information to Ollama
# -----------------------------------------

if found:

    prompt = f"""
    Answer the question using ONLY the source below.

    If the answer is not available in the source,
    say: I don't know.

    Source:
    {found}

    Question:
    {question}
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant. Use only the supplied source."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    answer = response.choices[0].message.content.strip()

    print("\nAI GENERATED ANSWER:")
    print(answer)

else:

    print("\nNo relevant document found.")
