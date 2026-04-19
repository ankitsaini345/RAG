"""
Factory for creating LLM providers based on configuration.
"""
from typing import Literal
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import OpenAIError
from .base import LLMProvider
from .openai_provider import OpenAILLMProvider
from .vertex_ai_provider import VertexAILLMProvider


def get_llm_provider() -> LLMProvider:
    """
    Create and return LLM provider based on configuration.
    
    The provider is selected via the LLM_PROVIDER environment variable.
    Supported providers:
    - "openai": Uses OpenAI (default)
    - "vertex_ai": Uses Google Vertex AI
    
    Returns:
        LLMProvider instance
        
    Raises:
        ValueError: If provider is unknown
        OpenAIError: If provider initialization fails
    """
    provider_type = settings.LLM_PROVIDER.lower().strip()
    
    if provider_type == "openai":
        logger.info("Using OpenAI provider")
        return OpenAILLMProvider()
    
    elif provider_type == "vertex_ai":
        logger.info("Using Vertex AI provider")
        return VertexAILLMProvider()
    
    else:
        available_providers = ["openai", "vertex_ai"]
        raise ValueError(
            f"Unknown LLM provider: '{provider_type}'. "
            f"Available providers: {', '.join(available_providers)}"
        )
