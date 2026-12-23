
from openai import OpenAI

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# 1. Agent Memory (State)
state = {
    "goal": "Plan a 2-day study trip to Islamabad under PKR 40,000",
    "budget": 40000,

    "history": [],          # Stores previous LLM responses

    "steps": 0,             # Current number of steps
    "max_steps": 5,         # Maximum allowed steps

    "errors": 0,            # Number of errors

    "human_cancelled": False,
    "goal_met": False
}


# 2. Check When the Agent Should Stop
def check_stop(state):

    if state["human_cancelled"]:
        return "Cancelled by human"

    if state["errors"] >= 3:
        return "Too many errors"

    if state["steps"] >= state["max_steps"]:
        return "Maximum steps reached"

    if state["goal_met"]:
        return "Goal completed"

    return None


# 3. Send Task to Local LLM
def ask_llm(state):

    # Include previous responses as context
    history = "\n".join(state["history"])

    prompt = f"""
    You are a travel planning agent.

    Goal: {state['goal']}

    Budget: PKR {state['budget']}

    Previous activities:
    {history}

    Suggest ONE useful next step for planning this trip.

    If the complete plan is ready, write GOAL_MET: YES.
    Otherwise, write GOAL_MET: NO.
    """

    # Send prompt to Ollama
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    # Return LLM's response
    return response.choices[0].message.content


# 4. Run the Agent
def run_agent(state):

    print("========== AGENT STARTED ==========")

    while True:

        # Check whether the agent should stop
        reason = check_stop(state)

        if reason:
            print("\nAgent stopped:", reason)
            break

        # Give the human a chance to stop the agent
        choice = input("\nPress Enter to continue or q to stop: ")

        if choice.lower() == "q":
            state["human_cancelled"] = True
            continue

        # Count this step
        state["steps"] += 1

        print(f"\n========== STEP {state['steps']} ==========")

        try:
            # Ask the LLM to perform one step
            answer = ask_llm(state)

            print("\nLLM RESPONSE:")
            print(answer)

            # Save the response in agent memory
            state["history"].append(answer)

            # Check if the LLM says the goal is complete
            if "GOAL_MET: YES" in answer.upper():
                state["goal_met"] = True

        except Exception as e:
            # If something goes wrong, count the error
            print("Error:", e)
            state["errors"] += 1


# 5. Start the Program
if __name__ == "__main__":
    run_agent(state)
