"""
Abstract base class for LLM providers.
"""
from abc import ABC, abstractmethod
from typing import List


class LLMProvider(ABC):
    """Base class for LLM providers."""
    
    @abstractmethod
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        pass
    
    @abstractmethod
    def generate_answer(self, query: str, context: str) -> str:
        """
        Generate answer using LLM with context.
        
        Args:
            query: User query
            context: Retrieved context
            
        Returns:
            Generated answer
        """
        pass
