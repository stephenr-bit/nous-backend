"""
Configuration settings for Nous backend
Loads from environment variables
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/nous"
    
    # CORS - Frontend URLs
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",  # Alternative
        "https://nous.vercel.app",  # Production frontend (update when deployed)
    ]
    
    # OpenAI
    OPENAI_API_KEY: str = ""
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_DIMENSIONS: int = 1536
    
    # Search & Connections
    SIMILARITY_THRESHOLD: float = 0.75  # 75% similarity to auto-connect
    MAX_CONNECTIONS_PER_NOTE: int = 10
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
