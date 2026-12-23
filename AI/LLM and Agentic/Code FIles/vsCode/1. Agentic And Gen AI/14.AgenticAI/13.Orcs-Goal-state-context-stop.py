
# ## 3. Goals, state, context and stopping criteria

# | Word | Simple meaning | Example (trip-booking agent) |
# |------|----------------|------------------------------|
# | **Goal** | What "done" looks like | "A flight and hotel booked under PKR 150,000" |
# | **State** | Everything the agent knows *right now* (a Python dict/object) | budget left, flights found, bookings made, step count |
# | **Context** | The part of the state we put into the LLM prompt this turn | the goal + last 3 tool results + current budget |
# | **Stopping criteria** | Rules that end the loop | goal met · max steps · budget spent · error · human said stop |

# **State ≠ context.** State can be huge (all history). Context must fit the LLM window, so we *select* from state.

# Always have **at least two** stopping criteria: one for *success* and one *safety limit* (max steps).



### Solved Example 3.1 — A number-guessing agent with explicit state and stopping
# The agent must find a secret number between 1 and 100. It uses a dataclass as **state**.

# - **Step 1:** define the state (goal, range, guesses, status).
# - **Step 2:** define the stopping rules: `found`, `max_steps`, `impossible` (range became empty).
# - **Step 3:** run with enough steps → success. Run with too few steps → safe stop.

# guessing_agent.py
# Number guessing agent: find a secret number between 1 and 100
# Part 1: Python decides the guess   (no LLM needed)
# Part 2: The LLM decides the guess  (needs Ollama + llama3.2)


# The six orchestration jobs:

# #	Job	Code	Why it matters
# 1	Set up state	low, high, guesses	The LLM has no memory between calls, so the code remembers everything.
# 2	Control the loop	for step in range(...)	The code decides how many turns the LLM gets.
# 3	Build the prompt	f"...between {low} and {high}..."	The code turns the current state into a question. The range shrinks every step, so the LLM sees new information each turn.
# 4	Check the output	re.findall(...), if not numbers	Never trust the LLM blindly. If it says "My guess is 50!", we take 50; if it gives no number, we skip that step.
# 5	Judge and update	if guess == secret, low = ..., high = ...	The code (not the LLM) checks the answer and updates the state.
# 6	Decide when to stop	return and the final print	Two exits: success, or the safety limit.


# guessing_agents.py
# Two agents that find a secret number between 1 and 100.
#   - guessing_agent      -> a Python RULE makes the decision
#   - llm_guessing_agent  -> the LLM makes the decision
# In both, the ORCHESTRATION (everything around the decision) is the same.
#
# Needs for the LLM part: pip install openai   +   ollama pull llama3.2

import re
from openai import OpenAI

# ---------- Connect to the local LLM (Ollama) ----------
client = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
MODEL = "llama3.2"


def ask_llm(question):
    """Send one question to the LLM and return its text answer."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": question}],
    )
    return response.choices[0].message.content


# =====================================================================
# AGENT 1: a Python rule makes the decision
# =====================================================================
def guessing_agent(secret, max_steps):

    # ORCHESTRATION: set up the state (the agent's memory)
    low = 1
    high = 100
    guesses = []

    # ORCHESTRATION: control the loop (number of turns = safety limit)
    for step in range(1, max_steps + 1):

        # DECISION: the rule picks the middle of the range
        guess = (low + high) // 2

        # ORCHESTRATION: remember the guess
        guesses.append(guess)
        print(f"Step {step}: guess = {guess}")

        # ORCHESTRATION: judge the result and update the state
        if guess == secret:
            print("Found it! Guesses:", guesses)
            return                        # ORCHESTRATION: stop (success)
        elif guess < secret:
            print("   Too low")
            low = guess + 1
        else:
            print("   Too high")
            high = guess - 1

    # ORCHESTRATION: stop (safety limit reached)
    print("Stopped: max steps reached. Guesses:", guesses)


# =====================================================================
# AGENT 2: the LLM makes the decision
# =====================================================================
def llm_guessing_agent(secret, max_steps):

    # ORCHESTRATION: set up the state (the agent's memory)
    low = 1
    high = 100
    guesses = []

    # ORCHESTRATION: control the loop (number of turns = safety limit)
    for step in range(1, max_steps + 1):

        # ORCHESTRATION: build the question from the current state
        question = (f"I am thinking of a number between {low} and {high}. "
                    "Guess it. Reply with ONE number only.")

        # DECISION: the LLM picks the guess
        answer = ask_llm(question)

        # ORCHESTRATION: check and clean the LLM's answer
        numbers = re.findall(r"\d+", answer)      # find numbers in the reply
        if not numbers:
            print(f"Step {step}: LLM did not give a number -> skip")
            continue
        guess = int(numbers[0])

        # ORCHESTRATION: remember the guess
        guesses.append(guess)
        print(f"Step {step}: LLM guesses {guess}")

        # ORCHESTRATION: judge the result and update the state
        if guess == secret:
            print("Found it! Guesses:", guesses)
            return                        # ORCHESTRATION: stop (success)
        elif guess < secret:
            print("   Too low")
            low = guess + 1
        else:
            print("   Too high")
            high = guess - 1

    # ORCHESTRATION: stop (safety limit reached)
    print("Stopped: max steps reached. Guesses:", guesses)


# =====================================================================
# RUN
# =====================================================================
print("=== Agent 1 (Python rule), 10 steps ===")
guessing_agent(secret=83, max_steps=10)

# print("\n=== Agent 1 (Python rule), only 3 steps ===")
# guessing_agent(secret=83, max_steps=3)

# print("\n=== Agent 2 (LLM), 10 steps ===")
# llm_guessing_agent(secret=83, max_steps=10)