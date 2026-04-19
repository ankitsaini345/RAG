"""
Pydantic models for request/response validation.
"""
from enum import Enum
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


class UserRole(str, Enum):
    """User roles for RBAC."""
    ADMIN = "admin"
    USER = "user"
    VIEWER = "viewer"


class User(BaseModel):
    """User model."""
    user_id: str
    username: str
    email: str
    role: UserRole = UserRole.USER
    is_active: bool = True


class Token(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class QueryRequest(BaseModel):
    """Query request model."""
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: Optional[int] = Field(default=5, ge=1, le=20)
    min_similarity: Optional[float] = Field(default=0.6, ge=0.0, le=1.0)


class SourceCitation(BaseModel):
    """Source citation model."""
    document_id: str
    filename: str
    page_number: Optional[int] = None
    chunk_index: int
    content_preview: str
    similarity_score: float


class QueryResponse(BaseModel):
    """Query response model."""
    query: str
    answer: str
    sources: List[SourceCitation]
    response_time_ms: float
    timestamp: datetime


class DocumentMetadata(BaseModel):
    """Document metadata model."""
    document_id: str
    filename: str
    upload_date: datetime
    file_size_bytes: int
    page_count: Optional[int] = None
    chunk_count: int
    status: str  # "processing", "completed", "failed"


class PDFUploadResponse(BaseModel):
    """PDF upload response model."""
    document_id: str
    filename: str
    message: str
    status: str


class DocumentList(BaseModel):
    """List of documents."""
    documents: List[DocumentMetadata]
    total: int


class HealthCheck(BaseModel):
    """Health check response."""
    status: str
    version: str
    components: dict


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str
    detail: Optional[str] = None
    timestamp: datetime
