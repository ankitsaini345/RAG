"""
API routes for RAG system.
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime

from app.core.logger import logger
from app.core.models import (
    QueryRequest, QueryResponse, PDFUploadResponse, 
    DocumentList, DocumentMetadata, HealthCheck, 
    UserRole, User, Token
)
from app.api.auth import (
    get_current_user, require_role, create_access_token,
    DemoUsers
)
from app.services.rag_service import RAGService
from app.services.pdf_service import PDFService
from app.core.exceptions import PDFProcessingError, OpenAIError
from app.core.config import settings


# Initialize services
rag_service = RAGService()
pdf_service = PDFService()

# Create routers
router = APIRouter()
auth_router = APIRouter(prefix="/auth", tags=["auth"])
query_router = APIRouter(prefix="/query", tags=["query"])
document_router = APIRouter(prefix="/documents", tags=["documents"])
health_router = APIRouter(prefix="/health", tags=["health"])


# ==================== Auth Routes ====================

@auth_router.post("/login", response_model=Token)
async def login(username: str, password: str) -> Token:
    """
    Login and get access token.
    
    Args:
        username: Username
        password: Password
        
    Returns:
        Token response
    """
    auth_result = DemoUsers.authenticate(username, password)
    if not auth_result:
        logger.warning(f"Failed login attempt for user: {username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    user_id, role = auth_result
    token = create_access_token(user_id, role)
    
    logger.info(f"User {username} logged in with role {role}")
    
    return Token(
        access_token=token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    )


# ==================== Query Routes ====================

@query_router.post("", response_model=QueryResponse)
async def query(
    request: QueryRequest,
    user: User = Depends(get_current_user)
) -> QueryResponse:
    """
    Query the RAG system.
    
    Args:
        request: Query request
        user: Current authenticated user
        
    Returns:
        QueryResponse with answer and sources
    """
    try:
        logger.info(f"Query from user {user.user_id}: {request.query[:100]}")
        
        response = rag_service.query(
            query_text=request.query,
            top_k=request.top_k or settings.TOP_K_DOCUMENTS,
            min_similarity=request.min_similarity or settings.MIN_SIMILARITY_SCORE
        )
        
        logger.info(f"Query processed successfully with {len(response.sources)} sources")
        return response
    except OpenAIError as e:
        logger.error(f"OpenAI error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OpenAI service error"
        )
    except Exception as e:
        logger.error(f"Query failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query processing failed"
        )


# ==================== Document Routes ====================

@document_router.post("/upload", response_model=PDFUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: User = Depends(require_role(UserRole.ADMIN, UserRole.USER))
) -> PDFUploadResponse:
    """
    Upload and ingest a PDF document.
    
    Args:
        file: PDF file to upload
        user: Current authenticated user
        
    Returns:
        Upload response with document ID
    """
    try:
        if not file.filename.endswith(".pdf"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are supported"
            )
        
        logger.info(f"Uploading document: {file.filename} by user {user.user_id}")
        
        # Read file content
        content = await file.read()
        
        # Process PDF
        file_id, chunks, page_count = pdf_service.process_pdf(content, file.filename)
        
        # Add to RAG system
        rag_service.add_documents_to_rag(chunks)
        
        logger.info(
            f"Document ingested successfully: {file.filename} "
            f"(ID: {file_id}, Pages: {page_count}, Chunks: {len(chunks)})"
        )
        
        return PDFUploadResponse(
            document_id=file_id,
            filename=file.filename,
            message="Document uploaded and ingested successfully",
            status="completed"
        )
    except PDFProcessingError as e:
        logger.error(f"PDF processing error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed"
        )


@document_router.get("", response_model=DocumentList)
async def list_documents(
    user: User = Depends(get_current_user)
) -> DocumentList:
    """
    List all documents in the system.
    
    Args:
        user: Current authenticated user
        
    Returns:
        List of documents
    """
    try:
        # Get collection info
        collection_info = rag_service.vector_db.get_collection_info()
        
        # For demo purposes, return basic document info
        documents = [
            DocumentMetadata(
                document_id="demo_doc_1",
                filename="sample_document.pdf",
                upload_date=datetime.now(),
                file_size_bytes=102400,
                page_count=10,
                chunk_count=45,
                status="completed"
            )
        ]
        
        return DocumentList(
            documents=documents,
            total=collection_info["count"]
        )
    except Exception as e:
        logger.error(f"Failed to list documents: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list documents"
        )


# ==================== Health Routes ====================

@health_router.get("", response_model=HealthCheck)
async def health_check() -> HealthCheck:
    """
    Health check endpoint.
    
    Returns:
        Health status
    """
    try:
        vector_db_status = "healthy"
        try:
            stats = rag_service.get_stats()
            vector_db_status = "healthy"
        except:
            vector_db_status = "unhealthy"
        
        return HealthCheck(
            status="healthy",
            version=settings.API_VERSION,
            components={
                "vector_db": vector_db_status,
                "openai_key_configured": bool(settings.OPENAI_API_KEY)
            }
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health check failed"
        )


@health_router.get("/stats")
async def get_stats(
    user: User = Depends(require_role(UserRole.ADMIN))
) -> dict:
    """
    Get system statistics (admin only).
    
    Args:
        user: Current authenticated user
        
    Returns:
        System statistics
    """
    try:
        return rag_service.get_stats()
    except Exception as e:
        logger.error(f"Failed to get stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get statistics"
        )


# Combine all routers
router.include_router(auth_router)
router.include_router(query_router)
router.include_router(document_router)
router.include_router(health_router)
