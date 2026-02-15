"""
Embeddings service - generates vector embeddings for notes
"""

from openai import AsyncOpenAI
from typing import List
import numpy as np

from app.config import settings

# Initialize OpenAI client
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def generate_embedding(text: str) -> List[float]:
    """
    Generate embedding vector for text using OpenAI
    
    Args:
        text: Text to embed (note content)
    
    Returns:
        List of floats (1536 dimensions)
    
    Example:
        embedding = await generate_embedding("API Gateway patterns")
        # Returns: [0.023, -0.891, 0.445, ..., 0.567]
    """
    
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set in environment variables")
    
    # Truncate text if too long (max 8191 tokens for OpenAI)
    max_chars = 30000  # Roughly 8k tokens
    if len(text) > max_chars:
        text = text[:max_chars]
    
    # Call OpenAI API
    response = await client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=text,
        encoding_format="float"
    )
    
    return response.data[0].embedding


async def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings for multiple texts in one API call
    More efficient for bulk operations
    
    Args:
        texts: List of texts to embed
    
    Returns:
        List of embedding vectors
    """
    
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not set in environment variables")
    
    # Truncate texts
    max_chars = 30000
    texts = [text[:max_chars] if len(text) > max_chars else text for text in texts]
    
    response = await client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=texts,
        encoding_format="float"
    )
    
    return [item.embedding for item in response.data]


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Calculate cosine similarity between two vectors
    
    Returns:
        Float between 0 and 1 (1 = identical, 0 = completely different)
    """
    vec1 = np.array(vec1)
    vec2 = np.array(vec2)
    
    dot_product = np.dot(vec1, vec2)
    norm1 = np.linalg.norm(vec1)
    norm2 = np.linalg.norm(vec2)
    
    return float(dot_product / (norm1 * norm2))


# Alternative: Self-hosted embeddings (commented out for now)
"""
from sentence_transformers import SentenceTransformer

# Load model once at startup
model = SentenceTransformer('all-MiniLM-L6-v2')

def generate_embedding_local(text: str) -> List[float]:
    '''Generate embedding using local model (384 dimensions)'''
    embedding = model.encode(text)
    return embedding.tolist()
"""
