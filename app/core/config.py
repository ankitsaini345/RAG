"""
Configuration management for the RAG system.
"""
import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # API Configuration
    API_TITLE: str = "Enterprise RAG System"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False, alias="DEBUG")
    
    # LLM Provider Configuration
    LLM_PROVIDER: str = Field(default="openai", alias="LLM_PROVIDER")  # "openai" or "vertex_ai"
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = Field(default="", alias="OPENAI_API_KEY")
    OPENAI_EMBEDDING_MODEL: str = "text-embedding-3-small"
    OPENAI_GPT_MODEL: str = "gpt-4-turbo"
    OPENAI_MAX_TOKENS: int = 2048
    OPENAI_TEMPERATURE: float = 0.7
    
    # Vertex AI Configuration
    VERTEX_AI_PROJECT_ID: str = Field(default="", alias="VERTEX_AI_PROJECT_ID")
    VERTEX_AI_LOCATION: str = Field(default="us-central1", alias="VERTEX_AI_LOCATION")
    VERTEX_AI_MODEL: str = "chat-bison"
    VERTEX_AI_EMBEDDING_MODEL: str = "textembedding-gecko"
    
    # Database Configuration
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "rag_documents"
    
    # PDF Storage
    PDF_UPLOAD_DIR: str = "./data/uploads"
    MAX_PDF_SIZE_MB: int = 50
    
    # JWT Configuration
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production", alias="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS Configuration
    ALLOWED_ORIGINS: list = ["http://localhost:3000", "http://localhost:8000"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/rag_system.log"
    
    # RAG Configuration
    TOP_K_DOCUMENTS: int = 5
    MIN_SIMILARITY_SCORE: float = 0.6
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "allow"


settings = Settings()
