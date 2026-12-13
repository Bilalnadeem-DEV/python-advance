# In your code, the chain is the sequence of steps that connects your 
# prompt, source documents, question, and LLM (Llama 3.2) to generate an answer.

# You are implementing a simple RAG (Retrieval-Augmented Generation) chain
# although your current code does not include a retrieval component.


# SYSTEM_RULES ─────────────┐
#                           |
# SOURCES ──────────────────┤
#                           ├──> format_messages()
# QUESTION ─────────────────┘
#                                   |
#                                   v
#                               role_map
#                                   |
#                                   v
#                          OpenAI API Client
#                                   |
#                                   v
#                             Ollama LLM
#                                   |
#                                   v
#                               Response



from openai import OpenAI
from langchain_core.prompts import ChatPromptTemplate


# =====================================================
# 1. CONNECT TO OLLAMA (LOCAL LLM SERVER)
# =====================================================
# OpenAI client is used to connect to Ollama.
# Ollama runs locally on our computer at port 11434.
#
# base_url:
# Specifies the local Ollama API endpoint.
#
# api_key:
# Ollama does not require a real OpenAI API key.
# We provide "ollama" as a placeholder.

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# =====================================================
# 2. SELECT THE DOWNLOADED LANGUAGE MODEL
# =====================================================
# Specify the model downloaded and available in Ollama.
# Llama 3.2 will process the prompt and generate answers.

model = "llama3.2"


# =====================================================
# 3. DEFINE THE NOT-FOUND MESSAGE
# =====================================================
# This is the exact message the model should return
# when the answer is not available in the provided sources.

NOT_FOUND = "I couldn't find this in the provided sources."


# =====================================================
# 4. DEFINE THE SYSTEM INSTRUCTIONS
# =====================================================
# System instructions define the behaviour of the LLM.
#
# These rules ensure that the model:
# 1. Uses ONLY the provided sources.
# 2. Cites factual statements using source IDs.
# 3. Returns NOT_FOUND if information is missing.
# 4. Does not guess or invent information.
# 5. Keeps answers within 3 sentences.

SYSTEM_RULES = f"""
You are the school's handbook assistant.

Rules:
1. Answer ONLY using the provided sources.
2. Cite every factual sentence using source IDs.
3. If information is missing, reply exactly: "{NOT_FOUND}"
4. Do not guess or invent facts.
5. Keep answers within 3 sentences.
"""


# =====================================================
# 5. CREATE THE PROMPT TEMPLATE (LANGCHAIN COMPONENT)
# =====================================================
# ChatPromptTemplate is a LangChain component.
#
# It defines the structure of the conversation.
#
# SYSTEM MESSAGE:
# Contains instructions that control the LLM.
#
# HUMAN MESSAGE:
# Contains the source documents and user's question.
#
# {sources} and {question} are placeholders.
# Actual values will be inserted in Step 8.

grounded_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_RULES),
    ("human", "Sources:\n{sources}\n\nQuestion: {question}")
])


# =====================================================
# 6. PROVIDE THE SOURCE DOCUMENTS
# =====================================================
# These documents provide the knowledge that the LLM
# must use to answer the user's question.
#
# S1 and S2 are source IDs used for citations.
#
# In this example, sources are manually provided.
# No automatic document retrieval is performed.

sources = """
[S1] Students who miss a final exam must submit a medical certificate within 5 working days.
A make-up exam is then scheduled by the department.

[S2] Late assignments lose 10% of marks per day.
"""


# =====================================================
# 7. DEFINE THE USER QUESTION
# =====================================================
# This is the question the user wants the LLM to answer.
# The answer must be based only on the provided sources.

question = "What happens if a student misses a final exam?"


# =====================================================
# 8. FORMAT THE PROMPT USING LANGCHAIN
# =====================================================
# format_messages() inserts the actual source documents
# and user question into the prompt template.
#
# It generates formatted LangChain message objects:
# - SystemMessage
# - HumanMessage
#
# These messages contain the instructions, sources
# and question and are ready to send to the LLM.

messages = grounded_prompt.format_messages(
    sources=sources,
    question=question
)


# =====================================================
# 9. MAP LANGCHAIN ROLES TO OPENAI API ROLES
# =====================================================
# LangChain uses the following message types:
# - system
# - human
# - ai
#
# The OpenAI-compatible API expects:
# - system
# - user
# - assistant
#
# Therefore, role_map converts LangChain message types
# into the roles accepted by Ollama's API.

role_map = {"system": "system", "human": "user", "ai": "assistant"}


# =====================================================
# 10. SEND THE FORMATTED PROMPT TO OLLAMA (LLM)
# =====================================================
# client.chat.completions.create() sends the messages
# to the selected Llama 3.2 model through Ollama.
#
# model:
# Specifies the language model to use.
#
# messages:
# Contains the system instructions, sources and question.
#
# The list comprehension converts each LangChain
# message into the OpenAI-compatible message format.
#
# temperature=0:
# Makes responses more consistent and less random.
#
# The model processes the prompt and generates an answer.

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

# Here above messages are being converted into disctionary
# [
#     {
#         "role": "system",
#         "content": "You are the school's handbook assistant..."
#     },
#     {
#         "role": "user",
#         "content": "Sources: ... Question: ..."
#     }
# ]


# =====================================================
# 11. PRINT THE FINAL ANSWER
# =====================================================
# response.choices[0].message.content extracts the
# generated text from the API response.
#
# Finally, print the answer produced by Llama 3.2.

print(response.choices[0].message.content)
