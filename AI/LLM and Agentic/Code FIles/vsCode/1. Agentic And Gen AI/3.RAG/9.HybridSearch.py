
import ollama
import numpy as np
import re


# ==================================================
# 1. MODEL CONFIGURATION
# ==================================================

CHAT_MODEL = "llama3.2"
EMBED_MODEL = "nomic-embed-text"


# ==================================================
# 2. DOCUMENTS
# ==================================================

documents = {
    "D1": "Order BK-1042 has been shipped. It is currently in transit.",

    "D2": "Customers can request a refund for damaged items within 14 days of delivery.",

    "D3": "Refunds above PKR 5,000 require manager approval. Never promise approval.",

    "D4": "Delivery inside Pakistan takes 3-7 working days.",

    "D5": "Customers can contact support for billing issues, duplicate charges and payment problems."
}


# ==================================================
# 3. KEYWORD SEARCH
# Find documents with matching words
# ==================================================

def keyword_search(question, k=5):

    results = []

    question_words = set(
        re.findall(r"\b[a-z0-9-]+\b", question.lower())
    )

    for doc_id, text in documents.items():

        document_words = set(
            re.findall(r"\b[a-z0-9-]+\b", text.lower())
        )

        score = len(question_words & document_words)

        if score > 0:
            results.append((score, doc_id, text))

    results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return results[:k]


# ==================================================
# 4. CREATE DOCUMENT EMBEDDINGS
# Convert documents into numerical vectors
# ==================================================

print("Creating document embeddings...")

doc_ids = list(documents.keys())
doc_texts = list(documents.values())

embedding_response = ollama.embed(
    model=EMBED_MODEL,
    input=doc_texts
)

doc_vectors = embedding_response.embeddings

print("Document embeddings created!")


# ==================================================
# 5. COSINE SIMILARITY
# Compare two vectors
# ==================================================

def cosine_similarity(a, b):

    a = np.array(a)
    b = np.array(b)

    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


# ==================================================
# 6. VECTOR SEARCH
# Find documents with similar meaning
# ==================================================

def vector_search(question, k=5):

    query_response = ollama.embed(
        model=EMBED_MODEL,
        input=question
    )

    query_vector = query_response.embeddings[0]

    results = []

    for i, doc_vector in enumerate(doc_vectors):

        score = cosine_similarity(
            query_vector,
            doc_vector
        )

        doc_id = doc_ids[i]
        text = documents[doc_id]

        results.append((score, doc_id, text))

    results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return results[:k]


# ==================================================
# 7. RECIPROCAL RANK FUSION (RRF)
# Combine keyword and vector rankings
# ==================================================

def rrf(*rankings, k=60):

    totals = {}

    for ranking in rankings:

        for rank, doc_id in enumerate(ranking, start=1):

            totals[doc_id] = (
                totals.get(doc_id, 0)
                + 1 / (k + rank)
            )

    return sorted(
        totals.items(),
        key=lambda x: x[1],
        reverse=True
    )


# ==================================================
# 8. HYBRID SEARCH
# Combine keyword and vector search
# ==================================================

def hybrid_search(question, k=3):

    keyword_ids = [
        doc_id
        for _, doc_id, _ in keyword_search(question, k=5)
    ]

    vector_ids = [
        doc_id
        for _, doc_id, _ in vector_search(question, k=5)
    ]

    print("  keyword:", keyword_ids)
    print("  vector :", vector_ids)

    return rrf(keyword_ids, vector_ids)[:k]


# ==================================================
# 9. GENERATION WITH OLLAMA
# Give retrieved documents to Llama
# ==================================================

def generate_answer(question, retrieved_ids):

    source_text = ""

    for doc_id in retrieved_ids:

        source_text += (
            f"\n[{doc_id}] {documents[doc_id]}\n"
        )

    prompt = f"""
    Answer the question using ONLY the sources below.

    Do not invent information.
    If the answer is unavailable, say "Not found".
    Cite the document IDs used in your answer.

    SOURCES:
    {source_text}

    QUESTION:
    {question}
    """

    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful customer support assistant."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        options={
            "temperature": 0
        }
    )

    return response.message.content


# ==================================================
# 10. TEST HYBRID SEARCH + GENERATION
# ==================================================

questions = [
    "BK-1042 shipped?",
    "get my money back"
]

for q in questions:

    print("\n" + "=" * 60)

    print("QUESTION:", q)

    # Hybrid retrieval
    results = hybrid_search(q, k=3)

    print("\nHYBRID RESULTS:")

    for doc_id, score in results:

        print(doc_id, round(score, 4))

    # Extract retrieved document IDs
    retrieved_ids = [
        doc_id
        for doc_id, score in results
    ]

    # Generate final answer
    answer = generate_answer(
        q,
        retrieved_ids
    )

    print("\nOLLAMA ANSWER:")
    print(answer)

    print("=" * 60)
