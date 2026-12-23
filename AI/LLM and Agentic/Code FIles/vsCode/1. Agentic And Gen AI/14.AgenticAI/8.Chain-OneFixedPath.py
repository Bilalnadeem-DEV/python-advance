# ### Solved Example 1.1 — A chain (one fixed path)
# **Task:** summarize a paragraph in one sentence.
# - **Step 1:** build the prompt from a template.
# - **Step 2:** call the LLM once.
# - **Step 3:** clean the output.

# There are no decisions — the path is always the same.


# chain_example.py
# A simple LLM CHAIN: one fixed path -> prompt -> LLM -> clean output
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


def summarize_chain(text):
    # Step 1: build the prompt from a fixed template
    prompt = f"Summarize the following text in one sentence:\n\n{text}"
    # Step 2: call the LLM exactly once
    answer = ask(prompt)
    # Step 3: clean the output (remove extra spaces/newlines)
    return answer.strip()


if __name__ == "__main__":
    text = """LangGraph is a library for building stateful, multi-step applications with LLMs.
It models your application as a graph: nodes are steps, edges decide what runs next,
and a shared state object is passed between them. It also supports saving progress."""

    print("CHAIN OUTPUT:", summarize_chain(text))