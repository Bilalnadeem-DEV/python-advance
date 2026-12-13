# The code will demonstrate two useful search techniques:
# 1. Query Rewriting: Convert an informal message into a clear search query.
# 2. Query Expansion: Generate three alternative search queries and merge their search results without duplicates.


import re
import math
from openai import OpenAI

# ==========================================
# 1. OLLAMA CONNECTION
# ==========================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"
EMBED_MODEL = "nomic-embed-text"


# ==========================================
# 2. SAMPLE DOCUMENTS
# ==========================================

DOCS = [
    {
        "id": 1,
        "text": "Refunds are given within 14 days for damaged items."
    },
    {
        "id": 2,
        "text": "Customers can return defective products within two weeks."
    },
    {
        "id": 3,
        "text": "If your product arrives broken, contact support for a refund."
    },
    {
        "id": 4,
        "text": "Delivery usually takes three to five business days."
    },
    {
        "id": 5,
        "text": "Refund requests require an order number and proof of purchase."
    },
    {
        "id": 6,
        "text": "Customers can exchange damaged products for replacement items."
    }
]


# ==========================================
# 3. EMBEDDING FUNCTION
# ==========================================

def embed(text):

    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )

    return response.data[0].embedding


# ==========================================
# 4. AI FUNCTION
# ==========================================

def ask_ai(system_prompt, user_message):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_message
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content.strip()

# temperature=0.3 controls how creative or predictable Llama 3.2's responses are.

# In simple words, it controls the randomness of the model's output.
# 1. Understanding temperature
# Temperature	Behaviour	Example
# 0.0	Very deterministic	Most predictable wording
# 0.3	Low randomness	Consistent, focused answers
# 0.7	More creative	More variation in wording
# 1.0	Higher randomness	More diverse responses


# ==========================================
# 5. COSINE SIMILARITY
# ==========================================

def cosine_similarity(a, b):

    dot_product = sum(x * y for x, y in zip(a, b))

    magnitude_a = math.sqrt(sum(x * x for x in a))
    magnitude_b = math.sqrt(sum(y * y for y in b))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


# ==========================================
# 6. PRECOMPUTE DOCUMENT EMBEDDINGS
# ==========================================

print("Creating document embeddings...")

DOC_EMBEDDINGS = {
    doc["id"]: embed(doc["text"])
    for doc in DOCS
}

print("Document embeddings ready!")


# ==========================================
# 7. VECTOR SEARCH
# ==========================================

def vector_search(query, k=3):

    query_embedding = embed(query)

    results = []

    for doc in DOCS:

        doc_embedding = DOC_EMBEDDINGS[doc["id"]]

        score = cosine_similarity(
            query_embedding,
            doc_embedding
        )

        results.append((
            score,
            doc["id"],
            doc["text"]
        ))

    results.sort(
        key=lambda x: x[0],
        reverse=True
    )

    return results[:k]


# ==========================================
# 8. QUERY REWRITING
# ==========================================

messy = "money back broken item??"

rewritten = ask_ai(
    "Rewrite the user's message into one clear, "
    "complete search query. Reply with the query only.",
    messy
)

print("\n========== QUERY REWRITING ==========")

print("Original :", messy)
print("Rewritten:", rewritten)

print(
    "Results  :",
    [r[1] for r in vector_search(rewritten, k=2)]
)


# ==========================================
# 9. QUERY EXPANSION
# ==========================================

reply = ask_ai(
    "Write 3 different ways to ask this question, "
    "one per line. No numbering, no extra text.",
    messy
)

versions = [
    re.sub(r"^\s*[-\d.)]+\s*", "", line).strip()
    for line in reply.splitlines()
    if line.strip()
][:3]


# ==========================================
# 10. SEARCH ALL QUERY VARIATIONS
# ==========================================

print("\n========== QUERY EXPANSION ==========")

found = {}

for v in versions:

    print("\nSearch:", v)

    for score, doc_id, text in vector_search(v, k=2):

        found[doc_id] = text


# ==========================================
# 11. MERGED RESULTS
# ==========================================

print("\n========== MERGED RESULTS ==========")

print("Unique document IDs:", list(found.keys()))

for doc_id, text in found.items():

    print(f"\nDocument ID: {doc_id}")
    print("Content:", text)
