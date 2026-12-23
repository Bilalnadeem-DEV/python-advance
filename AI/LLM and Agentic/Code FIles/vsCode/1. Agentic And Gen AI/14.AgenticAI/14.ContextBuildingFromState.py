
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 1. Agent Memory
state = {
    "goal": "Plan a 2-day study trip to Islamabad under PKR 40,000",

    "budget_left": 40000,

    "facts": {
        "travel_cost": 6000,
        "hotel_per_night": 9000,
        "trip_duration": "2 days"
    },

    "history": [
        "User decided to visit Islamabad for a study trip.",
        "Travel options were checked.",
        "Estimated round-trip travel cost is PKR 6,000.",
        "Hotels in Islamabad were searched.",
        "A hotel costing PKR 9,000 per night was found.",
        "Faisal Mosque was added to the places to visit.",
        "Pakistan Monument was added to the places to visit.",
        "The user selected a 2-day trip.",
        "Food expenses were estimated at PKR 3,000.",
        "Local transport expenses were estimated at PKR 2,000.",
        "The total estimated hotel cost is PKR 18,000."
    ]
}


# 2. Helper Functions

def add_event(state, event):
    state["history"].append(event)


def update_fact(state, key, value):
    state["facts"][key] = value


def update_budget(state, amount):
    state["budget_left"] -= amount


# 3. Build Context for LLM

def build_context(state, last_n=3):

    lines = [
        f"GOAL: {state['goal']}",

        f"BUDGET LEFT: PKR {state['budget_left']}",

        "KNOWN FACTS: " + ", ".join(
            f"{key} = {value}"
            for key, value in state["facts"].items()
        ),

        "RECENT EVENTS:"
    ]

    lines += [
        " - " + event
        for event in state["history"][-last_n:]
    ]

    return "\n".join(lines)


# 4. Send Context to Local LLM

def ask_llm(context, question):

    response = client.chat.completions.create(
        model=MODEL,

        messages=[
            {
                "role": "system",
                "content": """
                You are a helpful travel planning agent.
                Use the provided context to answer questions.
                Respect the user's budget.
                Do not invent confirmed bookings.
                """
            },

            {
                "role": "user",
                "content": f"""
                AGENT MEMORY:

                {context}

                QUESTION:

                {question}
                """
            }
        ],

        temperature=0.7
    )

    return response.choices[0].message.content


# 5. Run Agent

def run_agent(state):

    print("\n========== AGENT STARTED ==========")

    context = build_context(state, last_n=3)

    print("\n========== CONTEXT SENT TO LLM ==========")
    print(context)

    question = """
    Based on the available information:

    1. Calculate the estimated total trip cost.
    2. Calculate the remaining budget.
    3. Is the trip within the user's budget?
    4. Suggest the next planning step.
    """

    answer = ask_llm(context, question)

    print("\n========== LLM RESPONSE ==========")
    print(answer)

    add_event(state, "AI agent analyzed the trip budget.")

    return answer


# 6. Main Program

if __name__ == "__main__":

    run_agent(state)

    print("\n========== UPDATED MEMORY ==========")

    print("Total history events:", len(state["history"]))

    print("\nLatest event:")
    print(state["history"][-1])

    print("\nTotal events stored:", len(state["history"]))
    print("Events sent to LLM: 3")
