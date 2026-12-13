
from openai import OpenAI

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, AIMessage


# =====================================================
# 1. CONNECT TO OLLAMA USING OPENAI CLIENT
# =====================================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# =====================================================
# 2. SELECT THE MODEL
# =====================================================

model = "llama3.2"


# =====================================================
# 3. CREATE FUNCTION TO CALL OLLAMA
# =====================================================

def call_ollamaLLM(prompt_value):

    # Extract LangChain message objects
    messages = prompt_value.to_messages()

    # Convert LangChain roles into OpenAI API roles
    role_map = {
        "system": "system",
        "human": "user",
        "ai": "assistant"
    }

    # Send request to Ollama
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

    # Return generated answer
    return response.choices[0].message.content


# =====================================================
# 4. WRAP FUNCTION USING RUNNABLELAMBDA
# =====================================================

llm = RunnableLambda(call_ollamaLLM)


# =====================================================
# 5. CREATE OUTPUT PARSER
# =====================================================

parser = StrOutputParser()


# =====================================================
# 6. CREATE MEMORY PROMPT
# =====================================================
# MessagesPlaceholder inserts previous conversation
# messages into the prompt.
#
# history contains previous questions and answers.
# question contains the current user question.

memory_prompt = ChatPromptTemplate.from_messages([

    ("system", "You are a friendly assistant. Keep answers short."),

    MessagesPlaceholder("history"),

    ("human", "{question}")

])


# =====================================================
# 7. CREATE MEMORY CHAIN
# =====================================================
# Prompt ---> LLM ---> Parser

memory_chain = memory_prompt | llm | parser


# =====================================================
# 8. CREATE CONVERSATION HISTORY
# =====================================================
# This list stores previous user questions
# and assistant answers.

history = []


# =====================================================
# 9. CREATE CHAT FUNCTION
# =====================================================
# This function:
#
# 1. Receives the user's question.
# 2. Passes previous history to the chain.
# 3. Generates an answer.
# 4. Saves the user's question in history.
# 5. Saves the assistant's answer in history.
# 6. Returns the answer.

def chat(question):

    # Execute chain with previous conversation history
    answer = memory_chain.invoke({
        "history": history,
        "question": question
    })

    # Remember user's question
    history.append(
        HumanMessage(content=question)
    )

    # Remember assistant's answer
    history.append(
        AIMessage(content=answer)
    )

    return answer


# =====================================================
# 10. START CONVERSATION
# =====================================================

print("User: My name is Sara and I love mangoes.")
print("Assistant:", chat("My name is Sara and I love mangoes."))

print("\nUser: What is my name, and which fruit do I love?")
print("Assistant:", chat("What is my name, and which fruit do I love?"))


# =====================================================
# 11. DISPLAY REMEMBERED MESSAGES
# =====================================================

print("\nMessages remembered:", len(history))
