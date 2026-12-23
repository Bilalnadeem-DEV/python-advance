# They are called State Reducers because they define how updates to a state should be processed and combined with the existing state.
# In LangGraph, when a node returns an updated value, the reducer determines what happens to the old value.

# Import required libraries
from typing import TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, START, END


# STEP 1: Define the state structure
class CounterState(TypedDict):

    count: int
    # Normal field: new value replaces the old value

    log: Annotated[list[str], operator.add]
    # Reducer: new values are appended to the existing list


# STEP 2: Create Node A
def step_a(state):

    return {
        "count": state["count"] + 1,  # Increase count by 1
        "log": ["A ran"]              # Add a message to log
    }


# STEP 3: Create Node B
def step_b(state):

    return {
        "count": state["count"] + 10, # Increase count by 10
        "log": ["B ran"]               # Add another message to log
    }


# STEP 4: Build the graph
g = StateGraph(CounterState)

# Register both nodes
g.add_node("a", step_a)
g.add_node("b", step_b)

# Define execution order
g.add_edge(START, "a")
g.add_edge("a", "b")
g.add_edge("b", END)


# STEP 5: Compile the graph
app = g.compile()


# STEP 6: Execute with initial state
result = app.invoke({
    "count": 0,
    "log": ["start"]
})


# STEP 7: Print final state
print(result)