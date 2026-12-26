
import re
import logging
import sys
from openai import OpenAI

# Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

MODEL = "llama3.2"


# Ask the local LLM
def ask_llm(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0
    )

    return response.choices[0].message.content


# Hide sensitive information
def hide(text):
    text = re.sub(r"\S+@\S+", "[EMAIL]", text)
    text = re.sub(r"sk-\w+", "[KEY]", text)
    return text


# Create logging filter
class HideSecrets(logging.Filter):

    def filter(self, record):
        record.msg = hide(str(record.msg))
        record.args = ()
        return True


# Configure logger
logger = logging.getLogger("app")
logger.handlers = [logging.StreamHandler(sys.stdout)]
logger.addFilter(HideSecrets())
logger.setLevel(logging.INFO)
logger.propagate = False


# Send prompt to local LLM
prompt = """
Write a short message containing:
Email: sara@mail.com
API Key: sk-998877
"""

answer = ask_llm(prompt)

# Log the LLM response
logger.info("LLM Response: %s", answer)

# Log additional messages
logger.info("User sara@mail.com logged in")
logger.info("Using key sk-998877")
