# ## 8. Answer-level evaluation and human review
# Now we test the **whole answer**, for many questions at once:
# 1. Write a small **test set**: question + words the answer must contain.
# 2. Run RAG on every question and give a score.
# 3. Anything below the pass mark goes to a **human review** list.



import re

# ==========================================
# 1. HANDBOOK DOCUMENTS
# ==========================================

HANDBOOK = [
    {"id": "S1", "text": "Late assignments lose 10% of marks per day."},

    {"id": "S2", "text": "Students must keep 75% attendance to sit the final exam."},

    {"id": "S3", "text": "Students who miss a final exam must submit a medical certificate within 5 working days."},

    {"id": "S4", "text": "A make-up exam is then scheduled by the department."},

    {"id": "S5", "text": "The library opens at 8 AM on weekdays."},
]


# ==========================================
# 2. STOP WORDS
# ==========================================

STOP = {
    "the", "a", "is", "are", "do", "does",
    "i", "my", "to", "of", "at", "on",
    "what", "when", "how", "if", "for", "in"
}


# ==========================================
# 3. TOKENIZATION / CLEANING
# ==========================================

def words(text):

    return {
        w
        for w in re.findall(r"[a-z0-9%]+", text.lower())
        if w not in STOP
    }


# ==========================================
# 4. KEYWORD SEARCH
# ==========================================

def search(question, k=2):

    results = []

    query_words = words(question)

    for chunk in HANDBOOK:

        document_words = words(chunk["text"])

        # Count shared words

        score = len(query_words & document_words)

        results.append((
            score,
            chunk["id"],
            chunk["text"]
        ))

    # Highest score first

    results.sort(reverse=True)

    return results[:k]


# ==========================================
# 5. NOT FOUND MESSAGE
# ==========================================

NOT_FOUND = "I couldn't find this in the provided sources."


# ==========================================
# 6. TEST SEARCH
# ==========================================

question = "What happens if I miss the final exam?"

results = search(question, k=2)

print("Question:", question)

print("\nSearch Results:")

for score, doc_id, text in results:

    print(f"Score: {score} | ID: {doc_id} | {text}")


# ==========================================
# 7. CHECK IF RESULTS EXIST
# ==========================================

if not results or results[0][0] == 0:

    print("\n", NOT_FOUND)

else:

    print("\nRelevant documents found!")
