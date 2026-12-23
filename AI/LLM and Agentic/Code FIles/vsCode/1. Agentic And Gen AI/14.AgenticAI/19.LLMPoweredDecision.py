
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# Ask LLM to classify the complaint
def ask(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    return response.choices[0].message.content.strip().lower()


# Refund requests
requests = [
    {"id": "R1", "amount": 1200, "days": 5, "text": "Mug arrived broken."},
    {"id": "R2", "amount": 9000, "days": 10, "text": "Headphones stopped working."},
    {"id": "R3", "amount": 800, "days": 45, "text": "I don't like the colour."}
]


requests2 = [
    # Damaged items
    {"id": "R1", "amount": 1200, "days": 5, "text": "Mug arrived broken."},
    {"id": "R2", "amount": 2500, "days": 12, "text": "The laptop screen is cracked."},

    # Defective items
    {"id": "R3", "amount": 9000, "days": 10, "text": "Headphones stopped working."},
    {"id": "R4", "amount": 3000, "days": 8, "text": "The phone does not charge."},

    # Changed mind
    {"id": "R5", "amount": 800, "days": 15, "text": "I don't like the colour."},
    {"id": "R6", "amount": 4500, "days": 20, "text": "I changed my mind and don't want this product."},

    # Older than 30 days
    {"id": "R7", "amount": 1500, "days": 45, "text": "The shoes arrived damaged."},
    {"id": "R8", "amount": 9000, "days": 60, "text": "The television stopped working."},

    # High-value refunds
    {"id": "R9", "amount": 15000, "days": 5, "text": "The washing machine is defective."},
    {"id": "R10", "amount": 12000, "days": 10, "text": "I want to return this laptop because I dislike it."},

    # More realistic complaints
    {"id": "R11", "amount": 2000, "days": 3, "text": "The package arrived empty."},
    {"id": "R12", "amount": 1800, "days": 7, "text": "The product works perfectly, but I ordered the wrong size."},
]



# Python applies refund policy
def policy(amount, days, reason):
    if days > 30:
        return "DENY"
    if reason == "changed_mind":
        return "STORE CREDIT"
    if amount > 5000:
        return "MANAGER"
    return "AUTO-REFUND"


# Process requests
for r in requests:

    reason = ask(
        f"Classify this refund reason as damaged_item, defective, "
        f"or changed_mind. Return category only: {r['text']}"
    )

    if reason not in ["damaged_item", "defective", "changed_mind"]:
        reason = "unclear"

    decision = policy(r["amount"], r["days"], reason)

    print(r["id"], reason, "->", decision)
