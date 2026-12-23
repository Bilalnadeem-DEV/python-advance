# Every agent, however fancy, repeats four moves:

# ```
#         ┌──────────► OBSERVE  (what is the situation? read state / tool results)
#         │               │
#         │               ▼
#      VERIFY          DECIDE   (what should I do next? which tool? or stop?)
#  (did it work?)         │
#         ▲               ▼
#         └────────────  ACT    (call the tool / change the world)
# ```

# | Phase | Question it answers | Who usually does it |
# |-------|--------------------|---------------------|
# | Observe | What do I know right now? | Code reads state, tool outputs |
# | Decide | What is the best next action? | LLM (or rules) |
# | Act | Do it | Code runs the tool |
# | Verify | Did the action succeed? Are we done? | Code checks, sometimes LLM |

# **Verify is the step beginners forget.** Without it, the agent trusts every result — even wrong ones.


# ### Solved Example 2.1 — A restock agent with all four phases visible
# A shop keeps stock in a dictionary. The agent's goal: **every item must have at least 10 units**.
# - **Observe:** find items below 10.
# - **Decide:** pick the item with the *lowest* stock first (a simple rule).
# - **Act:** call `place_order(item, qty)`.
# - **Verify:** re-read the stock and confirm the item is now ≥ 10.

# We use pure Python here so you can see the loop without any LLM noise.


# restock_agent_llm.py — the same loop, but the LLM DECIDES
# Needs: pip install openai   and Ollama running with:  ollama pull llama3.2


# Simple restock agent: the LLM picks the item, Python does the rest
from openai import OpenAI

client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"

inventory = {"pens": 4, "notebooks": 25, "markers": 0, "staplers": 12}
MIN_STOCK = 10


def ask_llm(question):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": question}],
    )
    return response.choices[0].message.content


for step in range(1, 6):
    print("\n--- Step", step, "---")

    # 1. OBSERVE: which items are low?
    low = {}
    for item, amount in inventory.items():
        if amount < MIN_STOCK:
            low[item] = amount
    print("Low items:", low)

    if len(low) == 0:
        print("All items are OK. Done!")
        break

    # 2. DECIDE: ask the LLM which item to restock
    answer = ask_llm(
        f"These items are low: {low}. "
        "Which ONE item should be restocked first? Reply with the item name only."
    )
    item = answer.strip().lower()
    print("LLM chose:", item)

    if item not in low:            # the LLM gave a wrong name
        print("Not a low item, trying again...")
        continue

    # 3. ACT: order enough to reach 10
    qty = MIN_STOCK - inventory[item]
    inventory[item] = inventory[item] + qty
    print("Ordered", qty, item)

    # 4. VERIFY: is it OK now?
    print("Now", item, "=", inventory[item])


    # Sample questions

    # Sample stock to test with
low = {"pens": 4, "markers": 0}

# questions = [
#     # 1. Basic choice
#     f"These items are low: {low}. Which ONE item should be restocked first? Reply with the item name only.",

#     # 2. Different priorities
#     f"These items are low: {low}. Which ONE item should be restocked first? Pick the one with the LOWEST stock. Reply with the item name only.",
#     f"These items are low: {low}. Students write a lot in class. Which ONE item is most important to restock? Reply with the item name only.",
#     f"These items are low: {low}. Restock the items in alphabetical order. Which ONE comes first? Reply with the item name only.",

#     # 3. Longer answer (may break the agent)
#     f"These items are low: {low}. Which item should be restocked first, and why?",

#     # 4. Asking for the quantity
#     f"These items are low: {low}. Every item needs at least 10. How many pens should I order? Reply with a number only.",

#     # 5. General questions
#     "What does it mean when stock is below the minimum level?",
#     "Why should a shop restock the item with zero stock first?",
#     "Give me 3 reasons a shop runs out of stock.",
#     "If I have 4 pens and need 10, how many should I order?",
#     "Explain observe, decide, act and verify in one line each.",
# ]

# for number, question in enumerate(questions, start=1):
#     print(f"\n===== Question {number} =====")
#     print("Q:", question)
#     print("A:", ask_llm(question))