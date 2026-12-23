"""Streamlit UI for the agent service.   Run:  streamlit run agent_ui.py"""
import time
import pandas as pd
import requests
import streamlit as st

st.set_page_config(page_title="Agent Task Console", page_icon="🤖", layout="wide")
API = st.sidebar.text_input("API URL", "http://localhost:8000")
st.sidebar.caption("Start the API first:  uvicorn agent_service:app --port 8000")
st.title("🤖 Agent Task Console")

def call(method, path, **kw):
    try:
        r = requests.request(method, API + path, timeout=10, **kw)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error(f"Cannot reach the API at {API}. Is uvicorn running?")
    except requests.HTTPError as e:
        st.error(f"API error {e.response.status_code}: {e.response.text}")
    return None

examples = ["What is the weather in Lahore and 12*7?",
            "Send an email to dean@uni.edu.pk saying the lab moved to room 204",
            "Hello, who are you?"]
task_text = st.text_area("What should the agent do?", examples[0], height=90)
st.caption("Try: " + " · ".join(examples))
if st.button("▶ Run task", type="primary"):
    created = call("POST", "/tasks", json={"task": task_text, "user_id": "streamlit-user"})
    if created:
        st.session_state["task_id"] = created["id"]

tid = st.session_state.get("task_id")
if tid:
    status = call("GET", f"/tasks/{tid}")
    if status:
        c1, c2, c3 = st.columns(3)
        c1.metric("Task id", tid); c2.metric("Status", status["status"]); c3.metric("Steps", status["steps"])

        if status["status"] == "waiting_approval":
            st.warning("⚠️ Human approval needed before this action:")
            st.json(status["pending_action"])
            a, r = st.columns(2)
            if a.button("✅ Approve"):
                call("POST", f"/tasks/{tid}/approve", json={"approved": True, "reviewer": "ui"}); st.rerun()
            if r.button("❌ Reject"):
                call("POST", f"/tasks/{tid}/approve", json={"approved": False, "reviewer": "ui"}); st.rerun()
        elif status["status"] == "completed":
            st.success(status["result"])
        elif status["status"] in ("failed", "rejected"):
            st.error(status["result"])

        st.subheader("Trace")
        rows = call("GET", f"/tasks/{tid}/trace") or []
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

        if status["status"] in ("queued", "running"):
            time.sleep(1); st.rerun()            # simple polling until the task finishes
