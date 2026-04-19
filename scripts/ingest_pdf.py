"""
PDF ingestion script for bulk processing.
"""
import os
import sys
import argparse
from pathlib import Path
from typing import List

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.logger import logger
from app.services.pdf_service import PDFService
from app.services.rag_service import RAGService


def ingest_pdf_file(pdf_path: str, rag_service: RAGService, pdf_service: PDFService) -> bool:
    """
    Ingest a single PDF file.
    
    Args:
        pdf_path: Path to PDF file
        rag_service: RAG service instance
        pdf_service: PDF service instance
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Processing: {pdf_path}")
        
        # Read file
        with open(pdf_path, "rb") as f:
            content = f.read()
        
        # Process PDF
        filename = os.path.basename(pdf_path)
        file_id, chunks, page_count = pdf_service.process_pdf(content, filename)
        
        # Add to RAG system
        rag_service.add_documents_to_rag(chunks)
        
        logger.info(
            f"Successfully ingested: {filename} | "
            f"ID: {file_id} | Pages: {page_count} | Chunks: {len(chunks)}"
        )
        
        return True
    except Exception as e:
        logger.error(f"Failed to ingest {pdf_path}: {str(e)}")
        return False


def ingest_directory(directory: str) -> None:
    """
    Ingest all PDF files in a directory.
    
    Args:
        directory: Directory path containing PDF files
    """
    try:
        pdf_service = PDFService()
        rag_service = RAGService()
        
        pdf_files = list(Path(directory).glob("*.pdf"))
        
        if not pdf_files:
            logger.warning(f"No PDF files found in {directory}")
            return
        
        logger.info(f"Found {len(pdf_files)} PDF files to process")
        
        success_count = 0
        for pdf_path in pdf_files:
            if ingest_pdf_file(str(pdf_path), rag_service, pdf_service):
                success_count += 1
        
        logger.info(
            f"Ingestion complete: {success_count}/{len(pdf_files)} files processed successfully"
        )
        
        # Display stats
        stats = rag_service.get_stats()
        logger.info(f"System stats: {stats}")
    except Exception as e:
        logger.error(f"Ingestion failed: {str(e)}")
        raise


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Ingest PDF documents into the RAG system"
    )
    parser.add_argument(
        "path",
        help="Path to PDF file or directory containing PDFs"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    # Validate path
    if not os.path.exists(args.path):
        logger.error(f"Path not found: {args.path}")
        sys.exit(1)
    
    # Process
    if os.path.isfile(args.path):
        pdf_service = PDFService()
        rag_service = RAGService()
        success = ingest_pdf_file(args.path, rag_service, pdf_service)
        sys.exit(0 if success else 1)
    elif os.path.isdir(args.path):
        ingest_directory(args.path)
        sys.exit(0)
    else:
        logger.error(f"Invalid path: {args.path}")
        sys.exit(1)


if __name__ == "__main__":
    main()
