# workflow_example.py
# A simple WORKFLOW: fixed steps, with if/else routing written by US (not the LLM)
#   Step 1 (LLM)  -> classify the ticket
#   Step 2 (code) -> pick team + tone from a lookup table
#   Step 3 (LLM)  -> write the reply
# Needs: pip install openai   and Ollama running with:  ollama pull llama3.2

from openai import OpenAI

# ---- Connect to the local LLM (Ollama) ----
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"


def ask(prompt, system=None):
    """Send one prompt to the LLM and return its text answer."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=0,          # 0 = more predictable answers
    )
    return response.choices[0].message.content


ROUTING = {   # Step 2 is pure Python: a lookup table WE wrote
    "billing":   {"team": "Accounts",   "tone": "apologetic and precise"},
    "technical": {"team": "IT Support", "tone": "clear, step-by-step"},
    "general":   {"team": "Front Desk", "tone": "friendly"},
}


def classify(ticket):
    """Step 1: ask the LLM for ONE category word, then clean its answer."""
    answer = ask(
        "Classify this ticket. Answer with ONE word only - billing, technical or general.\n"
        f"Ticket: {ticket}\nCategory:"
    ).lower()
    # Small models sometimes add extra words ("Category: Billing."),
    # so we look for any allowed word inside the answer.
    for category in ROUTING:
        if category in answer:
            return category
    return "general"            # safety net: unknown answer -> general


def support_workflow(ticket):
    print("\nTICKET:", ticket)

    # Step 1: LLM classifies (forced to pick from a fixed list)
    category = classify(ticket)
    print("Step 1 - category      :", category)

    # Step 2: deterministic routing (no LLM)
    route = ROUTING[category]
    print("Step 2 - routed to     :", route["team"])

    # Step 3: LLM writes the reply in the chosen tone
    reply = ask(
        f"Reply to the customer in a {route['tone']} tone. Max 2 sentences.\n"
        f"Ticket: {ticket}"
    ).strip()
    print("Step 3 - reply         :", reply)
    return reply


if __name__ == "__main__":
    tickets = [
        "I was charged twice for my monthly subscription this month!",
        "The app crashes every time I open the settings page.",
        "What are your office hours on Saturday?",
    ]
    for t in tickets:
        support_workflow(t)