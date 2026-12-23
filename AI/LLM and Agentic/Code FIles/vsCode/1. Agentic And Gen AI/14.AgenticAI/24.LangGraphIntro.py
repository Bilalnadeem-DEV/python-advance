# ---
# ## 1. Why LangGraph? Explicit, stateful workflows

# A **graph** has:
# - **State** – one shared Python dict that travels through the graph (the agent's "memory" for this run).
# - **Nodes** – Python functions. Each receives the state and returns an **update**.
# - **Edges** – arrows that say which node runs next. **Conditional edges** choose at run time.

# ```
#           ┌────────┐      ┌──────────┐  tool_calls?  ┌────────┐
#  START ──►│  llm   │ ───► │  router  │ ──── yes ────►│ tools  │
#           └────────┘      └──────────┘               └───┬────┘
#               ▲                │ no                       │
#               │                ▼                          │
#               │               END                         │
#               └───────────────────────────────────────────┘
# ```

# | Plain Python loop | LangGraph |
# |-------------------|-----------|
# | Control flow hidden inside `if/while` | Control flow is **visible** as nodes/edges (can be drawn) |
# | Progress lost if the program crashes | **Checkpoints** save state after every step |
# | Pausing for a human is awkward | Built-in `interrupt()` and resume |
# | Retries hand-written | `RetryPolicy` per node |
# | Debugging with prints | Stream every step, inspect state history |

### Solved Example 1.1 — Hello, graph!
# - **Step 1:** define the state shape (`TypedDict`).
# - **Step 2:** write a node: a function `state -> partial update`.
# - **Step 3:** build the graph: add node, connect `START → node → END`.
# - **Step 4:** `compile()` and `invoke()` with an initial state.


from typing import TypedDict
from openai import OpenAI

from langgraph.graph import StateGraph, START, END


# STEP 1: Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# STEP 2: Define the state
class HelloState(TypedDict):
    name: str
    greeting: str


# STEP 3: Create a node
def greet(state: HelloState):

    # Get the name from the state
    name = state["name"]

    # Send prompt to local Llama 3.2
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a friendly greeting assistant."
            },
            {
                "role": "user",
                "content": f"Generate a short Assalam-o-Alaikum greeting for {name}."
            }
        ],
        temperature=0
    )

    # Extract the LLM response
    greeting = response.choices[0].message.content

    # Return the updated state field
    return {
        "greeting": greeting
    }


# STEP 4: Build the graph
builder = StateGraph(HelloState)

# Add the greeting node
builder.add_node("greet", greet)

# Define execution flow
builder.add_edge(START, "greet")
builder.add_edge("greet", END)


# STEP 5: Compile the graph
hello_app = builder.compile()


# STEP 6: Run the graph
result = hello_app.invoke({
    "name": "Ali",
    "greeting": ""
})


# STEP 7: Display the result
print("\nFinal Result:")
print("Name:", result["name"])
print("Greeting:", result["greeting"])