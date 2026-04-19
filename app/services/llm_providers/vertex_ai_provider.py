"""
Google Vertex AI LLM Provider implementation.
"""
from typing import List
try:
    import vertexai
    from vertexai.language_models import TextEmbeddingModel, ChatModel
    VERTEX_AI_AVAILABLE = True
except ImportError:
    VERTEX_AI_AVAILABLE = False

from app.core.config import settings
from app.core.logger import logger
from app.core.exceptions import OpenAIError
from .base import LLMProvider


class VertexAILLMProvider(LLMProvider):
    """Google Vertex AI LLM provider implementation."""
    
    def __init__(self):
        """Initialize Vertex AI client."""
        if not VERTEX_AI_AVAILABLE:
            raise OpenAIError(
                "Vertex AI dependencies not installed. "
                "Run: pip install google-cloud-aiplatform"
            )
        
        if not settings.VERTEX_AI_PROJECT_ID:
            raise OpenAIError("VERTEX_AI_PROJECT_ID not configured")
        
        try:
            # Initialize Vertex AI
            vertexai.init(
                project=settings.VERTEX_AI_PROJECT_ID,
                location=settings.VERTEX_AI_LOCATION
            )
            
            # Initialize models
            self.embedding_model = TextEmbeddingModel.from_pretrained(
                "textembedding-gecko@latest"
            )
            self.chat_model = ChatModel.from_pretrained("chat-bison@latest")
            
            logger.info(
                f"Initialized Vertex AI LLM Provider "
                f"(Project: {settings.VERTEX_AI_PROJECT_ID}, "
                f"Location: {settings.VERTEX_AI_LOCATION})"
            )
        except Exception as e:
            logger.error(f"Vertex AI initialization failed: {str(e)}")
            raise OpenAIError(f"Failed to initialize Vertex AI: {str(e)}")
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings using Vertex AI.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        try:
            embeddings = []
            for text in texts:
                # Vertex AI TextEmbeddingModel returns list of Embedding objects
                embedding_response = self.embedding_model.get_embeddings([text[:8191]])
                embeddings.append(embedding_response[0].values)
            
            logger.info(f"Generated {len(embeddings)} embeddings using Vertex AI")
            return embeddings
        except Exception as e:
            logger.error(f"Vertex AI embedding error: {str(e)}")
            raise OpenAIError(f"Failed to generate embeddings: {str(e)}")
    
    def generate_answer(self, query: str, context: str) -> str:
        """
        Generate answer using Vertex AI Chat Model (Bison).
        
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
            
            # Start a chat session
            chat = self.chat_model.start_chat()
            
            # Send message
            response = chat.send_message(prompt)
            
            answer = response.text.strip()
            logger.info("Generated answer using Vertex AI")
            return answer
        except Exception as e:
            logger.error(f"Vertex AI generation error: {str(e)}")
            raise OpenAIError(f"Failed to generate answer: {str(e)}")
