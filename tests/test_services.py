"""
Unit tests for RAG services.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from app.services.vector_db_service import VectorDBService
from app.services.pdf_service import PDFService
from app.services.rag_service import RAGService
from app.core.exceptions import VectorDBError, PDFProcessingError, OpenAIError


class TestVectorDBService:
    """Tests for VectorDBService."""
    
    @pytest.fixture
    def vector_db_service(self):
        """Create VectorDBService instance."""
        with patch('app.services.vector_db_service.chromadb'):
            return VectorDBService()
    
    def test_add_documents(self, vector_db_service):
        """Test adding documents."""
        embeddings = [[0.1, 0.2, 0.3]]
        documents = ["Test document"]
        metadatas = [{"source": "test"}]
        ids = ["doc_1"]
        
        result = vector_db_service.add_documents(
            embeddings, documents, metadatas, ids
        )
        
        assert result == ids
    
    def test_query_documents(self, vector_db_service):
        """Test querying documents."""
        vector_db_service.collection.query = Mock(return_value={
            "documents": [["Test content"]],
            "distances": [[0.1]],
            "metadatas": [[{"source": "test"}]]
        })
        
        docs, sims, metas = vector_db_service.query(
            embedding=[0.1, 0.2, 0.3],
            top_k=5,
            min_similarity=0.6
        )
        
        assert len(docs) > 0


class TestPDFService:
    """Tests for PDFService."""
    
    @pytest.fixture
    def pdf_service(self):
        """Create PDFService instance."""
        return PDFService()
    
    def test_save_uploaded_file(self, pdf_service):
        """Test saving uploaded file."""
        content = b"PDF content"
        filename = "test.pdf"
        
        file_id, file_path = pdf_service.save_uploaded_file(content, filename)
        
        assert file_id is not None
        assert file_path is not None
    
    def test_chunk_text(self, pdf_service):
        """Test chunking text."""
        text = "This is a test document. " * 100
        file_id = "doc_1"
        filename = "test.pdf"
        
        chunks = pdf_service.chunk_text(text, file_id, filename)
        
        assert len(chunks) > 0
        assert all("id" in chunk for chunk in chunks)


class TestRAGService:
    """Tests for RAGService."""
    
    @pytest.fixture
    def rag_service(self):
        """Create RAGService instance."""
        with patch('app.services.rag_service.VectorDBService'):
            return RAGService()
    
    def test_get_stats(self, rag_service):
        """Test getting statistics."""
        rag_service.vector_db.get_collection_info = Mock(
            return_value={
                "count": 10,
                "name": "test_collection"
            }
        )
        
        stats = rag_service.get_stats()
        
        assert stats["total_documents"] == 10
        assert stats["collection_name"] == "test_collection"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
