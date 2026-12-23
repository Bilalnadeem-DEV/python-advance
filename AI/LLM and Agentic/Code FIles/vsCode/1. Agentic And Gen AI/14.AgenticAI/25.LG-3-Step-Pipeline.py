    #    START
    #      |
    #      v
    #    STRIP
    #      |
    #      v
    #    LOWER
    #      |
    #      v
    #    COUNT
    #      |
    #      v
    #     END


from typing import TypedDict
from openai import OpenAI

from langgraph.graph import StateGraph, START, END


# STEP 1: Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# STEP 2: Plain Python implementation
def pipeline(text):

    text = text.strip()       # Remove extra spaces
    text = text.lower()       # Convert to lowercase

    return {
        "text": text,
        "words": len(text.split())
    }


print("PLAIN PYTHON:", pipeline("   Agents Use Tools   "))


# STEP 3: Define LangGraph state
class TextState(TypedDict):
    text: str
    words: int


# STEP 4: Create individual nodes

# Remove extra spaces
def strip_text(state: TextState):
    return {
        "text": state["text"].strip()
    }


# Convert text to lowercase
def lower_text(state: TextState):
    return {
        "text": state["text"].lower()
    }


# Count words
def count_words(state: TextState):
    return {
        "words": len(state["text"].split())
    }


# STEP 5: Build the graph
builder = StateGraph(TextState)

# Register nodes
builder.add_node("strip", strip_text)
builder.add_node("lower", lower_text)
builder.add_node("count", count_words)

# Define execution order
builder.add_edge(START, "strip")
builder.add_edge("strip", "lower")
builder.add_edge("lower", "count")
builder.add_edge("count", END)


# STEP 6: Compile the graph
text_app = builder.compile()


# STEP 7: Execute the graph
result = text_app.invoke({
    "text": "   Agents Use Tools   ",
    "words": 0
})

print("LANGGRAPH:", result)


# STEP 8: Display graph structure in Mermaid format
print("\nGRAPH DIAGRAM:")
print(text_app.get_graph().draw_mermaid())