"""
RAG (Retrieval-Augmented Generation) service.
"""
import time
from datetime import datetime
from typing import List, Dict
from openai import OpenAI
from app.core.logger import logger
from app.core.config import settings
from app.core.exceptions import OpenAIError
from app.core.models import QueryResponse, SourceCitation
from app.services.vector_db_service import VectorDBService


class RAGService:
    """Service for RAG operations."""
    
    def __init__(self):
        """Initialize RAG service."""
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        if not settings.OPENAI_API_KEY:
            logger.warning("OpenAI API key not set!")
        self.vector_db = VectorDBService()
        logger.info("Initialized RAG service")
    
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
                    model=settings.OPENAI_EMBEDDING_MODEL,
                    input=text[:8191]  # OpenAI max input size
                )
                embeddings.append(response.data[0].embedding)
            
            logger.info(f"Generated embeddings for {len(texts)} texts")
            return embeddings
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {str(e)}")
            raise OpenAIError(f"Failed to generate embeddings: {str(e)}")
    
    def add_documents_to_rag(self, chunks: List[Dict]) -> None:
        """
        Add chunked documents to RAG system.
        
        Args:
            chunks: List of document chunks with metadata
        """
        try:
            if not chunks:
                logger.warning("No chunks to add to RAG")
                return
            
            # Extract chunk content
            documents = [chunk["content"] for chunk in chunks]
            ids = [chunk["id"] for chunk in chunks]
            metadatas = [chunk["metadata"] for chunk in chunks]
            
            # Generate embeddings
            embeddings = self.generate_embeddings(documents)
            
            # Add to vector DB
            self.vector_db.add_documents(embeddings, documents, metadatas, ids)
            logger.info(f"Added {len(chunks)} chunks to RAG system")
        except Exception as e:
            logger.error(f"Failed to add documents to RAG: {str(e)}")
            raise
    
    def query(
        self,
        query_text: str,
        top_k: int = settings.TOP_K_DOCUMENTS,
        min_similarity: float = settings.MIN_SIMILARITY_SCORE
    ) -> QueryResponse:
        """
        Query the RAG system and get an answer.
        
        Args:
            query_text: Query text
            top_k: Number of top documents to retrieve
            min_similarity: Minimum similarity threshold
            
        Returns:
            QueryResponse with answer and sources
        """
        start_time = time.time()
        
        try:
            # Generate query embedding
            query_embedding = self.generate_embeddings([query_text])[0]
            
            # Retrieve documents
            documents, similarities, metadatas = self.vector_db.query(
                query_embedding,
                top_k=top_k,
                min_similarity=min_similarity
            )
            
            if not documents:
                logger.warning(f"No relevant documents found for query: {query_text}")
                return QueryResponse(
                    query=query_text,
                    answer="No relevant documents found in the knowledge base.",
                    sources=[],
                    response_time_ms=round((time.time() - start_time) * 1000, 2),
                    timestamp=datetime.now()
                )
            
            # Build context from retrieved documents
            context = "\n\n".join(documents)
            
            # Generate answer using GPT
            answer = self._generate_answer(query_text, context)
            
            # Create citations
            sources = [
                SourceCitation(
                    document_id=meta["document_id"],
                    filename=meta["filename"],
                    chunk_index=meta.get("chunk_index", 0),
                    content_preview=doc[:200] + "..." if len(doc) > 200 else doc,
                    similarity_score=round(sim, 3)
                )
                for doc, sim, meta in zip(documents, similarities, metadatas)
            ]
            
            response_time = round((time.time() - start_time) * 1000, 2)
            logger.info(f"Query processed in {response_time}ms, found {len(sources)} sources")
            
            return QueryResponse(
                query=query_text,
                answer=answer,
                sources=sources,
                response_time_ms=response_time,
                timestamp=datetime.now()
            )
        except OpenAIError:
            raise
        except Exception as e:
            logger.error(f"Failed to process query: {str(e)}")
            raise OpenAIError(f"Failed to process query: {str(e)}")
    
    def _generate_answer(self, query: str, context: str) -> str:
        """
        Generate answer using GPT with context.
        
        Args:
            query: User query
            context: Retrieved context
            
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
                model=settings.OPENAI_GPT_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=settings.OPENAI_MAX_TOKENS,
                temperature=settings.OPENAI_TEMPERATURE
            )
            
            answer = response.choices[0].message.content.strip()
            logger.info("Generated answer using GPT")
            return answer
        except Exception as e:
            logger.error(f"Failed to generate answer: {str(e)}")
            raise OpenAIError(f"Failed to generate answer: {str(e)}")
    
    def get_stats(self) -> Dict:
        """Get RAG system statistics."""
        try:
            collection_info = self.vector_db.get_collection_info()
            return {
                "total_documents": collection_info["count"],
                "collection_name": collection_info["name"],
                "embedding_model": settings.OPENAI_EMBEDDING_MODEL,
                "gpt_model": settings.OPENAI_GPT_MODEL
            }
        except Exception as e:
            logger.error(f"Failed to get stats: {str(e)}")
            return {"error": str(e)}
