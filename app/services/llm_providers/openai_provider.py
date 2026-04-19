"""
OpenAI LLM Provider implementation.
"""
from typing import List
from openai import OpenAI
from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import OpenAIError
from .base import LLMProvider


class OpenAILLMProvider(LLMProvider):
    """OpenAI LLM provider implementation."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        if not settings.OPENAI_API_KEY:
            raise OpenAIError("OPENAI_API_KEY not configured")
        
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.embedding_model = settings.OPENAI_EMBEDDING_MODEL
        self.chat_model = settings.OPENAI_GPT_MODEL
        logger.info(f"Initialized OpenAI LLM Provider (Model: {self.chat_model})")
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings using OpenAI.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        try:
            embeddings = []
            for text in texts:
                response = self.client.embeddings.create(
                    model=self.embedding_model,
                    input=text[:8191]  # OpenAI max input size
                )
                embeddings.append(response.data[0].embedding)
            
            logger.info(f"Generated {len(embeddings)} embeddings using OpenAI")
            return embeddings
        except Exception as e:
            logger.error(f"OpenAI embedding error: {str(e)}")
            raise OpenAIError(f"Failed to generate embeddings: {str(e)}")
    
    def generate_answer(self, query: str, context: str) -> str:
        """
        Generate answer using OpenAI GPT.
        
        Args:
            query: User query
            context: Retrieved context from documents
            
        Returns:
            Generated answer
        """
        try:
            prompt = f"""You are a helpful assistant that answers questions based on provided documents.

Context from documents:
{context}

Question: {query}

Please provide a comprehensive answer based on the context above. If the context doesn't contain relevant information, say so."""
            
            response = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )
            
            answer = response.choices[0].message.content.strip()
            logger.info("Generated answer using OpenAI")
            return answer
        except Exception as e:
            logger.error(f"OpenAI generation error: {str(e)}")
            raise OpenAIError(f"Failed to generate answer: {str(e)}")
