"""
PDF ingestion and processing service.
"""
import os
import uuid
from pathlib import Path
from typing import List, Dict, Tuple
import pypdf
from app.core.logger import logger
from app.core.config import settings
from app.core.exceptions import PDFProcessingError


class PDFService:
    """Service for handling PDF ingestion and processing."""
    
    def __init__(self):
        """Initialize PDF service."""
        self.upload_dir = settings.PDF_UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)
        logger.info(f"Initialized PDF service with directory: {self.upload_dir}")
    
    def save_uploaded_file(self, file_content: bytes, original_filename: str) -> Tuple[str, str]:
        """
        Save uploaded PDF file.
        
        Args:
            file_content: File content as bytes
            original_filename: Original filename
            
        Returns:
            Tuple of (file_id, file_path)
        """
        try:
            # Validate file size
            file_size_mb = len(file_content) / (1024 * 1024)
            if file_size_mb > settings.MAX_PDF_SIZE_MB:
                raise PDFProcessingError(
                    f"File size {file_size_mb:.2f}MB exceeds maximum of {settings.MAX_PDF_SIZE_MB}MB"
                )
            
            # Generate unique file ID
            file_id = str(uuid.uuid4())
            file_path = os.path.join(self.upload_dir, f"{file_id}.pdf")
            
            # Save file
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            logger.info(f"Saved PDF file: {file_path} (ID: {file_id})")
            return file_id, file_path
        except Exception as e:
            logger.error(f"Failed to save PDF file: {str(e)}")
            raise PDFProcessingError(f"Failed to save PDF file: {str(e)}")
    
    def extract_text_from_pdf(self, file_path: str) -> Tuple[str, int]:
        """
        Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, page_count)
        """
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"PDF file not found: {file_path}")
            
            text = ""
            page_count = 0
            
            with open(file_path, "rb") as pdf_file:
                pdf_reader = pypdf.PdfReader(pdf_file)
                page_count = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            logger.info(f"Extracted text from PDF with {page_count} pages")
            return text, page_count
        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {str(e)}")
            raise PDFProcessingError(f"Failed to extract text from PDF: {str(e)}")
    
    def chunk_text(self, text: str, file_id: str, filename: str) -> List[Dict]:
        """
        Split text into chunks with metadata.
        
        Args:
            text: Full text to chunk
            file_id: Document ID
            filename: Original filename
            
        Returns:
            List of chunk dictionaries with metadata
        """
        try:
            chunks = []
            chunk_size = settings.CHUNK_SIZE
            overlap = settings.CHUNK_OVERLAP
            
            # Split text into sentences/chunks
            lines = text.split("\n")
            current_chunk = ""
            chunk_index = 0
            
            for line in lines:
                if len(current_chunk) + len(line) < chunk_size:
                    current_chunk += line + "\n"
                else:
                    if current_chunk.strip():
                        chunk_id = f"{file_id}_chunk_{chunk_index}"
                        chunks.append({
                            "id": chunk_id,
                            "content": current_chunk.strip(),
                            "metadata": {
                                "document_id": file_id,
                                "filename": filename,
                                "chunk_index": chunk_index,
                                "chunk_size": len(current_chunk),
                            }
                        })
                        chunk_index += 1
                    
                    # Create overlap
                    current_chunk = current_chunk[-overlap:] + line + "\n"
            
            # Add last chunk
            if current_chunk.strip():
                chunk_id = f"{file_id}_chunk_{chunk_index}"
                chunks.append({
                    "id": chunk_id,
                    "content": current_chunk.strip(),
                    "metadata": {
                        "document_id": file_id,
                        "filename": filename,
                        "chunk_index": chunk_index,
                        "chunk_size": len(current_chunk),
                    }
                })
            
            logger.info(f"Created {len(chunks)} chunks from PDF")
            return chunks
        except Exception as e:
            logger.error(f"Failed to chunk text: {str(e)}")
            raise PDFProcessingError(f"Failed to chunk text: {str(e)}")
    
    def process_pdf(self, file_content: bytes, filename: str) -> Tuple[str, List[Dict], int]:
        """
        Complete PDF processing pipeline.
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            
        Returns:
            Tuple of (file_id, chunks, page_count)
        """
        try:
            # Save file
            file_id, file_path = self.save_uploaded_file(file_content, filename)
            
            # Extract text
            text, page_count = self.extract_text_from_pdf(file_path)
            
            # Chunk text
            chunks = self.chunk_text(text, file_id, filename)
            
            logger.info(
                f"Successfully processed PDF: {filename} "
                f"(ID: {file_id}, Pages: {page_count}, Chunks: {len(chunks)})"
            )
            
            return file_id, chunks, page_count
        except Exception as e:
            logger.error(f"Failed to process PDF {filename}: {str(e)}")
            raise PDFProcessingError(f"Failed to process PDF: {str(e)}")
