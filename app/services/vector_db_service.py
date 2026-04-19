"""
Vector Database Service using Chroma.
"""
import os
import uuid
from typing import List, Dict, Tuple
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.logger import logger
from app.core.config import settings
from app.core.exceptions import VectorDBError


class VectorDBService:
    """Service for managing Chroma vector database."""
    
    def __init__(self):
        """Initialize Chroma client."""
        try:
            persist_dir = settings.CHROMA_PERSIST_DIR
            os.makedirs(persist_dir, exist_ok=True)
            
            # Initialize persistent Chroma client
            self.client = chromadb.PersistentClient(path=persist_dir)
            
            # Get or create collection
            self.collection = self.client.get_or_create_collection(
                name=settings.CHROMA_COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
            
            logger.info(f"Initialized Chroma DB at {persist_dir}")
        except Exception as e:
            logger.error(f"Failed to initialize Chroma DB: {str(e)}")
            raise VectorDBError(f"Failed to initialize vector database: {str(e)}")
    
    def add_documents(
        self,
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict],
        ids: List[str]
    ) -> List[str]:
        """
        Add documents with their embeddings to the collection.
        
        Args:
            embeddings: List of embedding vectors
            documents: List of document texts
            metadatas: List of metadata dictionaries
            ids: List of document IDs
            
        Returns:
            List of added document IDs
        """
        try:
            self.collection.add(
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            logger.info(f"Added {len(ids)} documents to vector DB")
            return ids
        except Exception as e:
            logger.error(f"Failed to add documents to vector DB: {str(e)}")
            raise VectorDBError(f"Failed to add documents: {str(e)}")
    
    def query(
        self,
        embedding: List[float],
        top_k: int = 5,
        min_similarity: float = 0.6
    ) -> Tuple[List[str], List[float], List[Dict]]:
        """
        Query similar documents from the collection.
        
        Args:
            embedding: Query embedding vector
            top_k: Number of top results to return
            min_similarity: Minimum similarity score threshold
            
        Returns:
            Tuple of (documents, distances, metadatas)
        """
        try:
            results = self.collection.query(
                query_embeddings=[embedding],
                n_results=top_k,
                include=["documents", "distances", "metadatas"]
            )
            
            # Extract and filter by similarity score
            documents = results["documents"][0]
            distances = results["distances"][0]  # These are actually cosine distances
            metadatas = results["metadatas"][0]
            
            # Convert distances to similarity scores (1 - distance)
            similarities = [1 - d for d in distances]
            
            # Filter by minimum similarity
            filtered_results = [
                (doc, sim, meta)
                for doc, sim, meta in zip(documents, similarities, metadatas)
                if sim >= min_similarity
            ]
            
            if filtered_results:
                documents, similarities, metadatas = zip(*filtered_results)
                return list(documents), list(similarities), list(metadatas)
            
            return [], [], []
        except Exception as e:
            logger.error(f"Failed to query vector DB: {str(e)}")
            raise VectorDBError(f"Failed to query documents: {str(e)}")
    
    def delete_document(self, document_id: str) -> None:
        """
        Delete a document from the collection.
        
        Args:
            document_id: ID of document to delete
        """
        try:
            self.collection.delete(ids=[document_id])
            logger.info(f"Deleted document {document_id} from vector DB")
        except Exception as e:
            logger.error(f"Failed to delete document {document_id}: {str(e)}")
            raise VectorDBError(f"Failed to delete document: {str(e)}")
    
    def count(self) -> int:
        """
        Get total number of documents in collection.
        
        Returns:
            Number of documents
        """
        try:
            return self.collection.count()
        except Exception as e:
            logger.error(f"Failed to get collection count: {str(e)}")
            raise VectorDBError(f"Failed to get collection count: {str(e)}")
    
    def get_collection_info(self) -> Dict:
        """Get collection metadata."""
        try:
            return {
                "name": self.collection.name,
                "count": self.collection.count(),
                "metadata": self.collection.metadata
            }
        except Exception as e:
            logger.error(f"Failed to get collection info: {str(e)}")
            raise VectorDBError(f"Failed to get collection info: {str(e)}")
