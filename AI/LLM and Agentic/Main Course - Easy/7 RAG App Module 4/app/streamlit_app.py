"""Chat screen for the School Handbook RAG. Run with:  streamlit run streamlit_app.py"""
import requests
import streamlit as st

API = "http://localhost:8000"

st.title("School Handbook Assistant")

# Sidebar: choose school, upload a document
school = st.sidebar.selectbox("School", ["green_valley", "blue_hills"])
uploaded = st.sidebar.file_uploader("Add a document", type=["txt", "md", "csv"])
if uploaded and st.sidebar.button("Upload"):
    r = requests.post(f"{API}/ingest", data={"tenant": school},
                      files={"file": (uploaded.name, uploaded.getvalue())}, timeout=60)
    st.sidebar.write(r.json())

# Chat: remember messages while the page is open
if "messages" not in st.session_state:
    st.session_state.messages = []

for role, text in st.session_state.messages[-6:]:          # show only the last 3 turns
    st.chat_message(role).write(text)

question = st.chat_input("Ask about the handbook")
if question:
    st.chat_message("user").write(question)
    r = requests.post(f"{API}/query", timeout=60,
                      json={"tenant": school, "user": "demo-student", "question": question})
    data = r.json()
    reply = data.get("answer") or data.get("detail", "Something went wrong")
    if data.get("sources"):
        reply += "\n\nSources: " + ", ".join(data["sources"])
    st.chat_message("assistant").write(reply)
    st.session_state.messages += [("user", question), ("assistant", reply)]
