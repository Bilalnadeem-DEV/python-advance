AI Course files - teach the folders in number order.

Setup (once):
  pip install openai langchain-core langchain-text-splitters pydantic fastapi uvicorn python-multipart httpx streamlit requests pytest
  ollama pull llama3.2
  ollama pull nomic-embed-text

1 LangChain                          - LangChain_Made_Easy.ipynb
2 Grounded QA practice               - easy examples: answer only from sources
3 RAG Module 1                       - RAG_Made_Easy.ipynb
4 Retrieval Module 2                 - Retrieval_Made_Easy.ipynb
5 Answers and Evaluation Module 3    - notebook + structured answer + prompt injection demo
6 Tool Calling                       - Tool_Calling_Made_Easy.ipynb
7 RAG App Module 4                   - notebook; app/ holds the finished API, Streamlit screen and tests
     Run:  uvicorn rag_api:app --reload      (terminal 1, inside app/)
           streamlit run streamlit_app.py    (terminal 2, inside app/)
           pytest test_rag.py
Extra                                - the customer-support pipeline converted to LangChain

Slides: each numbered folder has its slide deck as a PDF (folder 2 is practice only, no slides).
For an editable PowerPoint, open the deck online and use Share > Export.
