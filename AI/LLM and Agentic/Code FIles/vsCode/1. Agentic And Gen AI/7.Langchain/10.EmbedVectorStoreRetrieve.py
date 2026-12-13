
# ============================================================
# COMPLETE RAG NOTEBOOK
# Ollama + LangChain + InMemoryVectorStore
# Chat Model: llama3.2
# Embedding Model: nomic-embed-text
# ============================================================


# ============================================================
# 1. INSTALL REQUIRED LIBRARIES
# ============================================================

# Run this separately in Jupyter if packages are missing:
# %pip install -U openai langchain-core langchain-text-splitters


# ============================================================
# 2. IMPORT LIBRARIES
# ============================================================

import re
import hashlib

from openai import OpenAI

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser


# ============================================================
# 3. CONNECT TO OLLAMA USING OPENAI CLIENT
# ============================================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# ============================================================
# 4. SELECT MODELS
# ============================================================

model = "llama3.2"

EMBED_MODEL = "nomic-embed-text"


# ============================================================
# 5. PROVIDE HANDBOOK DOCUMENT
# ============================================================

handbook = """
Late assignments lose 10% of marks per day.

Students must keep 75% attendance to sit the final exam.

The library opens at 8 AM on weekdays.

The school bus leaves at 7:30 AM.

Students who miss a final exam must submit a medical
certificate within 5 working days.

A make-up exam is then scheduled by the department.

Students can apply for scholarships through the
student affairs department.
"""


# ============================================================
# 6. SPLIT DOCUMENT INTO SMALLER CHUNKS
# ============================================================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=100,
    chunk_overlap=20,
    separators=["\n\n", "\n", ". ", " "],
    keep_separator="end"
)

chunks = splitter.split_text(handbook)

print("Total chunks:", len(chunks))


# ============================================================
# 7. CONVERT CHUNKS INTO DOCUMENT OBJECTS
# ============================================================

docs = [
    Document(
        page_content=chunk,
        metadata={
            "source": "handbook.txt",
            "chunk": i
        }
    )
    for i, chunk in enumerate(chunks)
]

print("\nCREATED DOCUMENTS")

for doc in docs:
    print(doc.metadata, "|", doc.page_content)


# ============================================================
# 8. CREATE BACKUP EMBEDDING FUNCTION ----------------------------------------- NOT USED FOR THIS EXERCISE
# ============================================================
# This is only a fallback.
# It is NOT a semantic embedding model.

def backup_embed(text, size=64):

    vector = [0.0] * size

    for word in re.findall(r"[a-z0-9]+", text.lower()):

        index = (
            int(hashlib.md5(word.encode()).hexdigest(), 16)
            % size
        )

        vector[index] += 1

    return vector


# ============================================================
# 9. CREATE CUSTOM OLLAMA EMBEDDINGS CLASS
# ============================================================

class OllamaEmbeddings(Embeddings):

    def embed_documents(self, texts):

        # Generate embeddings using Ollama
        result = client.embeddings.create(
            model=EMBED_MODEL,
            input=texts
        )

        return [
            item.embedding
            for item in result.data
        ]

    def embed_query(self, text):

        # Generate embedding for user question
        return self.embed_documents([text])[0]


# ============================================================
# 10. CREATE EMBEDDING OBJECT
# ============================================================

embeddings = OllamaEmbeddings()


# ============================================================
# 11. CREATE IN-MEMORY VECTOR STORE
# ============================================================
# Documents are converted into vectors and stored.

store = InMemoryVectorStore.from_documents(
    docs,
    embedding=embeddings
)

print("\nVector store created successfully!")


# ============================================================
# 12. CREATE RETRIEVER
# ============================================================
# k=2 means retrieve the two most relevant chunks.

retriever = store.as_retriever(
    search_kwargs={"k": 2}
)


# ============================================================
# 13. TEST RETRIEVER
# ============================================================

test_question = "When does the library open?"

retrieved_docs = retriever.invoke(test_question)

print("\nRETRIEVED DOCUMENTS")

for doc in retrieved_docs:
    print(doc.metadata, "|", doc.page_content)


# ============================================================
# 14. CREATE FUNCTION TO CALL OLLAMA CHAT MODEL
# ============================================================

def call_ollamaLLM(prompt_value):

    messages = prompt_value.to_messages()

    role_map = {
        "system": "system",
        "human": "user",
        "ai": "assistant"
    }

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": role_map[msg.type],
                "content": msg.content
            }
            for msg in messages
        ],
        temperature=0
    )

    return response.choices[0].message.content


# ============================================================
# 15. WRAP FUNCTION USING RUNNABLELAMBDA
# ============================================================

llm = RunnableLambda(call_ollamaLLM)


# ============================================================
# 16. CREATE OUTPUT PARSER
# ============================================================

parser = StrOutputParser()


# ============================================================
# 17. CREATE RAG PROMPT TEMPLATE
# ============================================================
# Context contains retrieved documents.
# Question contains the user's question.

rag_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are a school's handbook assistant.

        Answer ONLY using the provided context.

        Rules:
        1. Do not use outside knowledge.
        2. Cite every factual sentence using source IDs.
        3. If information is missing, reply exactly:
           I could not find the source.
        4. Do not guess or invent facts.
        5. Keep answers within 3 sentences.
        """
    ),

    (
        "human",
        """
        Context:
        {context}

        Question:
        {question}

        Answer:
        """
    )

])


# ============================================================
# 18. CREATE FUNCTION TO FORMAT RETRIEVED DOCUMENTS
# ============================================================
# Convert retrieved Document objects into text.
# Include source and chunk information for citations.

def format_docs(documents):

    return "\n\n".join(
        f"[S{doc.metadata['chunk'] + 1}] {doc.page_content}"
        for doc in documents
    )


# ============================================================
# 19. CREATE COMPLETE RAG CHAIN
# ============================================================
# Step 1: Retrieve relevant documents.
# Step 2: Format documents into context.
# Step 3: Pass context and question to prompt.
# Step 4: Send prompt to Ollama.
# Step 5: Parse the output into a string.

rag_chain = (

    {
        "context": (
            RunnableLambda(lambda x: x["question"])
            | retriever
            | RunnableLambda(format_docs)
        ),

        "question": RunnableLambda(lambda x: x["question"])
    }

    | rag_prompt
    | llm
    | parser

)


# ============================================================
# 20. ASK MULTIPLE QUESTIONS
# ============================================================

questions = [

    "What is the penalty for late assignments?",

    "What is the minimum attendance requirement?",

    "When does the library open?",

    "When does the school bus leave?",

    "What happens if a student misses a final exam?",

    "How can students apply for scholarships?",

    "What happens if a student misses a regular class?"

]


# ============================================================
# 21. RUN THE COMPLETE RAG CHAIN
# ============================================================
# The same RAG chain is reused for every question.

for question in questions:

    response = rag_chain.invoke({
        "question": question
    })

    print("\n" + "=" * 65)
    print("QUESTION:", question)
    print("-" * 65)
    print("ANSWER:", response)
    print("=" * 65)


# ============================================================
# 22. INTERACTIVE QUESTION-ANSWERING
# ============================================================
# Keep asking questions until the user types exit.

print("\nINTERACTIVE HANDBOOK ASSISTANT")
print("Type 'exit' to stop.\n")

while True:

    question = input("You: ")

    if question.lower().strip() == "exit":
        print("Assistant: Goodbye!")
        break

    response = rag_chain.invoke({
        "question": question
    })

    print("\nAssistant:", response)
    print()







# 1. Questions whose answers exist in the handbook
# #

# Question

# Expected answer

# 1

# What is the penalty for late assignments?

# 10% marks per day

# 2

# What is the minimum attendance requirement?

# 75%

# 3

# When does the library open?

# 8 AM on weekdays

# 4

# When does the school bus leave?

# 7:30 AM

# 5

# What happens if a student misses a final exam?

# Medical certificate within 5 working days

# 6

# Who schedules the make-up exam?

# The department

# 7

# How can students apply for scholarships?

# Through the student affairs department

# 2. Questions whose answers are NOT in the handbook
# These test whether your RAG application can avoid making up answers.

# #

# Question

# 1

# What is the school's dress code?

# 2

# How much is the annual tuition fee?

# 3

# Who is the school principal?

# 4

# What is the school's contact number?

# 5

# When does the library close?

# 6

# How many holidays do students get annually?