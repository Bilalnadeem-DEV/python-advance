"""Agent service - FastAPI endpoints for agent tasks, status, traces and approvals.
Run:  uvicorn agent_service:app --reload --port 8000      Docs: http://localhost:8000/docs"""
import json, os, re, time, uuid
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from typing import Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field

MAX_STEPS = int(os.getenv("AGENT_MAX_STEPS", "6"))
TOOL_TIMEOUT_S = float(os.getenv("TOOL_TIMEOUT_S", "10"))
SENSITIVE_TOOLS = {"send_email"}
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# ------------------------------- tools -------------------------------
WEATHER = {"lahore": "18°C, smog", "karachi": "27°C, humid", "islamabad": "12°C, clear"}
def get_weather(city: str) -> str:
    return WEATHER.get(city.lower(), f"weather data not available for {city}")
def calculator(expression: str) -> str:
    if not set(expression) <= set("0123456789+-*/(). "):
        raise ValueError("only arithmetic is allowed")
    return str(eval(expression))
def send_email(to: str, subject: str, body: str) -> str:
    return f"email sent to {to} (subject: {subject})"

TOOLS = {"get_weather": get_weather, "calculator": calculator, "send_email": send_email}
def _schema(name, desc, props):
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": {p: {"type": "string"} for p in props}, "required": props}}}
TOOL_SCHEMAS = [_schema("get_weather", "Current weather for a city in Pakistan", ["city"]),
                _schema("calculator", "Evaluate arithmetic such as 12*7", ["expression"]),
                _schema("send_email", "Send an email (requires human approval)", ["to", "subject", "body"])]

# ------------------------------- LLM ---------------------------------
_client = None
def _use_mock():
    global _client
    if os.getenv("MOCK_LLM") == "1":
        return True
    try:
        from openai import OpenAI
        _client = _client or OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
        _client.with_options(max_retries=0, timeout=2).models.list()
        return False
    except Exception:
        return True

def _mock_decide(messages):
    user = next(m["content"] for m in reversed(messages) if m["role"] == "user")
    turn = messages[[i for i, m in enumerate(messages) if m["role"] == "user"][-1] + 1:]
    if any(m["role"] == "tool" for m in turn):
        return {"content": "Result: " + " | ".join(m["content"] for m in turn if m["role"] == "tool"), "tool_calls": []}
    calls, t = [], user.lower()
    for c in ["lahore", "karachi", "islamabad", "murree"]:
        if c in t: calls.append({"name": "get_weather", "arguments": {"city": c.title()}})
    m = re.search(r"\d+\s*[\*\+\-/]\s*\d+", user)
    if m: calls.append({"name": "calculator", "arguments": {"expression": m.group()}})
    e = re.search(r"[\w.]+@[\w.]+", user)
    if e and "email" in t: calls.append({"name": "send_email", "arguments": {"to": e.group(), "subject": "Message from agent", "body": user}})
    for c in calls: c["id"] = "call_" + uuid.uuid4().hex[:6]
    return {"content": "" if calls else "I am a course assistant. I can check weather, calculate and send emails.", "tool_calls": calls}

def llm_decide(messages):
    if _use_mock():
        return _mock_decide(messages)
    r = _client.chat.completions.create(model=MODEL, messages=messages, tools=TOOL_SCHEMAS, temperature=0, timeout=60)
    msg = r.choices[0].message
    calls = [{"id": tc.id, "name": tc.function.name, "arguments": json.loads(tc.function.arguments or "{}")} for tc in (msg.tool_calls or [])]
    return {"content": msg.content or "", "tool_calls": calls}

# ------------------------------- storage & tracing -------------------
TASKS: dict = {}
_pool = ThreadPoolExecutor(max_workers=4)

def redact(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", str(text))
    text = re.sub(r"\b\d{5}-?\d{7}-?\d\b", "[CNIC]", text)
    return re.sub(r"(?:\+92|0)3\d{2}[- ]?\d{7}", "[PHONE]", text)

def trace(task, kind, **data):
    task["trace"].append({"step": task["steps"], "t_ms": int((time.time() - task["t0"]) * 1000), "kind": kind,
                          **{k: redact(json.dumps(v) if not isinstance(v, str) else v) for k, v in data.items()}})

# ------------------------------- agent loop --------------------------
def _execute(call):
    if call["name"] not in TOOLS:
        return f"ERROR: unknown tool {call['name']}"
    future = _pool.submit(TOOLS[call["name"]], **call["arguments"])
    try:
        return str(future.result(timeout=TOOL_TIMEOUT_S))
    except FutureTimeout:
        return f"ERROR: tool timed out after {TOOL_TIMEOUT_S}s"
    except Exception as e:
        return f"ERROR: {e}"

def _process_calls(task, calls, approved_id=None):
    """Run tool calls in order. Returns False if we must pause for approval."""
    for i, call in enumerate(calls):
        if call["name"] in SENSITIVE_TOOLS and call["id"] != approved_id:
            task.update(status="waiting_approval", pending_calls=calls[i:])
            trace(task, "approval_requested", tool=call["name"], args=call["arguments"])
            return False
        result = _execute(call)
        trace(task, "tool_result", tool=call["name"], args=call["arguments"], result=result[:200])
        task["messages"].append({"role": "tool", "tool_call_id": call["id"], "content": result})
    return True

def run_agent(task_id: str):
    task = TASKS[task_id]
    task["status"] = "running"
    try:
        while task["steps"] < MAX_STEPS:
            task["steps"] += 1
            reply = llm_decide(task["messages"])
            task["messages"].append({"role": "assistant", "content": reply["content"],
                **({"tool_calls": [{"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": json.dumps(c["arguments"])}}
                                   for c in reply["tool_calls"]]} if reply["tool_calls"] else {})})
            if not reply["tool_calls"]:
                task.update(status="completed", result=reply["content"])
                trace(task, "final", answer=reply["content"][:300]); return
            trace(task, "decide", tools=[c["name"] for c in reply["tool_calls"]])
            if not _process_calls(task, reply["tool_calls"]):
                return                                        # paused for a human
        task.update(status="failed", result=f"Stopped: reached max steps ({MAX_STEPS})")
        trace(task, "stopped", reason="max_steps")
    except Exception as e:
        task.update(status="failed", result=f"Internal error: {e}")
        trace(task, "error", error=str(e))

# ------------------------------- API ---------------------------------
class TaskRequest(BaseModel):
    task: str = Field(min_length=3, max_length=500, examples=["What is the weather in Lahore and 12*7?"])
    user_id: str = "anonymous"

class TaskView(BaseModel):
    id: str
    status: str
    result: Optional[str] = None
    steps: int
    pending_action: Optional[dict] = None

class Approval(BaseModel):
    approved: bool
    reviewer: str = "human"

app = FastAPI(title="Agent Task Service", version="1.0")

def _view(t):
    pend = t["pending_calls"][0] if t["status"] == "waiting_approval" else None
    return TaskView(id=t["id"], status=t["status"], result=t["result"], steps=t["steps"],
                    pending_action={"tool": pend["name"], "args": pend["arguments"]} if pend else None)

@app.get("/health")
def health():
    return {"ok": True, "llm": "mock" if _use_mock() else MODEL, "tasks": len(TASKS)}

@app.post("/tasks", status_code=202, response_model=TaskView)
def create_task(req: TaskRequest, bg: BackgroundTasks):
    tid = uuid.uuid4().hex[:8]
    TASKS[tid] = {"id": tid, "user": req.user_id, "status": "queued", "result": None, "steps": 0, "t0": time.time(),
                  "trace": [], "pending_calls": [],
                  "messages": [{"role": "system", "content": "You are a course assistant. Use tools when helpful. Be brief."},
                               {"role": "user", "content": req.task}]}
    trace(TASKS[tid], "task_received", text=req.task)
    bg.add_task(run_agent, tid)
    return _view(TASKS[tid])

@app.get("/tasks/{task_id}", response_model=TaskView)
def get_task(task_id: str):
    if task_id not in TASKS:
        raise HTTPException(404, "task not found")
    return _view(TASKS[task_id])

@app.get("/tasks/{task_id}/trace")
def get_trace(task_id: str):
    if task_id not in TASKS:
        raise HTTPException(404, "task not found")
    return TASKS[task_id]["trace"]

@app.post("/tasks/{task_id}/approve", response_model=TaskView)
def approve(task_id: str, body: Approval, bg: BackgroundTasks):
    t = TASKS.get(task_id)
    if not t:
        raise HTTPException(404, "task not found")
    if t["status"] != "waiting_approval":
        raise HTTPException(409, f"task is {t['status']}, not waiting for approval")
    calls = t["pending_calls"]; t["pending_calls"] = []
    trace(t, "approval_decision", approved=body.approved, reviewer=body.reviewer)
    if not body.approved:
        t.update(status="rejected", result=f"Action '{calls[0]['name']}' was rejected by {body.reviewer}.")
        return _view(t)
    t["status"] = "running"
    def resume():
        if _process_calls(t, calls, approved_id=calls[0]["id"]):
            run_agent(task_id)
    bg.add_task(resume)
    return _view(t)
