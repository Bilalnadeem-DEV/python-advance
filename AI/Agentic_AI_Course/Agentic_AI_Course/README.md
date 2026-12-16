# Agentic AI course: notebooks

| Notebook | Topics |
|---|---|
| Module1_Agentic_AI_Foundations.ipynb | Chain vs workflow vs agent, agent loop, state/context/stopping, tool calling, schemas & validation, planning, deterministic vs LLM, HITL, evaluation & traces, risks |
| Module2_LangGraph_Stateful_Agents.ipynb | LangGraph state, reducers, routing, tool nodes, cycles & limits, checkpoints & resume, memory store, retries & idempotency, interrupts, debugging |
| Module3_Agent_Patterns_MultiAgent.ipynb | Workflow patterns, planner/executor, tool routing, bounded retrieval, handoffs, multi-agent cost, shared vs isolated state, guardrails, budgets, failure taxonomy, architecture choice |
| Module4_Agent_Evaluation_and_Deployment.ipynb | Task/step evaluation, golden tasks, tool-call scoring, timeouts/retries, approvals, PII-safe logging, injection, FastAPI, Streamlit, Azure Foundry, operations |

Setup:
    pip install -U openai pydantic langgraph fastapi uvicorn httpx streamlit pandas requests
    ollama pull llama3.2        # optional: without Ollama every notebook runs on a built-in mock LLM

All notebooks connect to Ollama through the OpenAI client (base_url http://localhost:11434/v1, model llama3.2).
Set USE_MOCK = True in the setup cell to force mock mode in class.
Module 4 writes agent_service.py, agent_ui.py and Dockerfile; copies are included here.
Run the app:  uvicorn agent_service:app --port 8000   then   streamlit run agent_ui.py

Slides (PDF, one per module) are in the Slides folder. Each matches the live deck as of 16 Dec 2026.
For editable PowerPoint versions, open the deck in Claude and use Share > Export > PowerPoint.
