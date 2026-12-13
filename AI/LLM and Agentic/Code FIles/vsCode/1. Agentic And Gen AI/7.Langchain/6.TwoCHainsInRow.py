
from openai import OpenAI

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_core.output_parsers import StrOutputParser


# =====================================================
# 1. CONNECT TO OLLAMA
# =====================================================

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)


# =====================================================
# 2. SELECT MODEL
# =====================================================

model = "llama3.2"


# =====================================================
# 3. CREATE FUNCTION TO CALL OLLAMA
# =====================================================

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


# =====================================================
# 4. WRAP FUNCTION USING RUNNABLELAMBDA
# =====================================================

llm = RunnableLambda(call_ollamaLLM)


# =====================================================
# 5. CREATE OUTPUT PARSER
# =====================================================

parser = StrOutputParser()


# =====================================================
# 6. CREATE FIRST PROMPT FUNCTION
# =====================================================
# This function creates the slogan prompt template.
# It accepts the shop name as input.

def slogan_prompt():

    return ChatPromptTemplate.from_template(
        "Write a 5-word slogan for a {shop}. "
        "Reply with the slogan only."
    )


# =====================================================
# 7. CREATE SECOND PROMPT FUNCTION
# =====================================================
# This function creates the translation prompt template.
# It accepts the generated slogan through {text}.

def translate_prompt():

    return ChatPromptTemplate.from_template(
        "Translate into Urdu. "
        "Reply with the translation only:\n{text}"
    )


# =====================================================
# 8. CREATE FIRST CHAIN: SLOGAN GENERATOR
# =====================================================

slogan_chain = (
    slogan_prompt()
    | llm
    | parser
)


# =====================================================
# 9. CREATE SECOND CHAIN: URDU TRANSLATOR
# =====================================================

translate_chain = (
    translate_prompt()
    | llm
    | parser
)


# =====================================================
# 10. CONNECT BOTH CHAINS INTO ONE CHAIN
# =====================================================
# First chain generates the slogan.
# Lambda converts the output into {"text": slogan}.
# Second chain receives the slogan and translates it.

both = (
    slogan_chain
    | (lambda s: {"text": s})
    | translate_chain
)


# =====================================================
# 11. INVOKE THE COMPLETE CHAIN
# =====================================================

response = both.invoke({
    "shop": "bakery in Lahore"
})


# =====================================================
# 12. PRINT FINAL OUTPUT
# =====================================================

print("Urdu Translation:", response)
