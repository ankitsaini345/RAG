"""
Initialize the RAG system with sample data and setup.
"""
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.logger import logger
from app.core.config import settings
from app.services.vector_db_service import VectorDBService
from app.services.rag_service import RAGService


def initialize_system():
    """Initialize the RAG system."""
    logger.info("Initializing RAG System...")
    
    try:
        # Create necessary directories
        directories = [
            settings.PDF_UPLOAD_DIR,
            settings.CHROMA_PERSIST_DIR,
            Path(settings.LOG_FILE).parent
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            logger.info(f"Ensured directory exists: {directory}")
        
        # Initialize vector DB
        vector_db = VectorDBService()
        collection_info = vector_db.get_collection_info()
        logger.info(f"Vector DB initialized: {collection_info}")
        
        # Initialize RAG service
        rag_service = RAGService()
        stats = rag_service.get_stats()
        logger.info(f"RAG Service initialized: {stats}")
        
        logger.info("✅ System initialization complete!")
        logger.info(f"API will be available at http://localhost:8000")
        logger.info(f"API Docs at http://localhost:8000/docs")
        
        return True
    except Exception as e:
        logger.error(f"System initialization failed: {str(e)}")
        return False


if __name__ == "__main__":
    success = initialize_system()
    sys.exit(0 if success else 1)
