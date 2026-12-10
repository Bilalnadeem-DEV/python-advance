
from openai import OpenAI
import numpy as np

# 1. Connect to local Ollama
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

# 2. Select embedding model
model = "nomic-embed-text"

# 3. Input sentences
sentences = [
    "I love this phone",
    "This mobile is great",
    "The bus was late"
]

# 4. Generate embeddings
response = client.embeddings.create(
    model=model,
    input=sentences
)

# 5. Extract embeddings
e = np.array([
    item.embedding for item in response.data
])

print("Shape:", e.shape)

# 6. Calculate cosine similarity
norm = np.linalg.norm(e, axis=1, keepdims=True)
normalized = e / norm

similarity = normalized @ normalized.T

print("\nCosine Similarity:")
print(np.round(similarity, 2))
