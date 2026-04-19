"""
Custom exception classes for the RAG system.
"""
from fastapi import HTTPException, status


class RAGException(Exception):
    """Base exception for RAG system."""
    pass


class AuthenticationError(RAGException):
    """Raised when authentication fails."""
    pass


class AuthorizationError(RAGException):
    """Raised when user lacks required permissions."""
    pass


class DocumentNotFoundError(RAGException):
    """Raised when document is not found."""
    pass


class PDFProcessingError(RAGException):
    """Raised when PDF processing fails."""
    pass


class VectorDBError(RAGException):
    """Raised when vector database operations fail."""
    pass


class OpenAIError(RAGException):
    """Raised when OpenAI API calls fail."""
    pass


def auth_exception_handler(exc: AuthenticationError):
    """Handle authentication errors."""
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=str(exc),
        headers={"WWW-Authenticate": "Bearer"},
    )


def authorization_exception_handler(exc: AuthorizationError):
    """Handle authorization errors."""
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=str(exc),
    )


def rag_exception_handler(exc: RAGException):
    """Handle general RAG exceptions."""
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=str(exc),
    )
