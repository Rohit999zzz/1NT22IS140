"""
Pydantic models for request/response validation.
"""
from typing import List, Optional
from pydantic import BaseModel, HttpUrl, Field


class QueryRequest(BaseModel):
    """Request model for document query."""
    documents: HttpUrl = Field(..., description="URL to the document (PDF, DOCX)")
    questions: List[str] = Field(..., min_items=1, description="List of questions to answer")


class QueryResponse(BaseModel):
    """Response model for document query."""
    answers: List[str] = Field(..., description="List of answers corresponding to the questions")


class DocumentSection(BaseModel):
    """Model for document section with metadata."""
    content: str
    page_number: Optional[int] = None
    section_type: Optional[str] = None
    confidence_score: Optional[float] = None


class RetrievalResult(BaseModel):
    """Model for retrieval results."""
    sections: List[DocumentSection]
    query: str
    total_sections: int
