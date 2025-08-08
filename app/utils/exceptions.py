"""
Custom exceptions and error handling utilities.
"""
import logging
from typing import Any, Dict, Optional
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)


class DocumentProcessingError(Exception):
    """Exception raised when document processing fails."""
    
    def __init__(self, message: str, document_url: Optional[str] = None):
        self.message = message
        self.document_url = document_url
        super().__init__(self.message)


class EmbeddingError(Exception):
    """Exception raised when embedding operations fail."""
    
    def __init__(self, message: str, operation: Optional[str] = None):
        self.message = message
        self.operation = operation
        super().__init__(self.message)


class LLMError(Exception):
    """Exception raised when LLM operations fail."""
    
    def __init__(self, message: str, model: Optional[str] = None):
        self.message = message
        self.model = model
        super().__init__(self.message)


class QueryTimeoutError(Exception):
    """Exception raised when query processing times out."""
    
    def __init__(self, message: str, timeout_seconds: Optional[int] = None):
        self.message = message
        self.timeout_seconds = timeout_seconds
        super().__init__(self.message)


def create_http_exception(
    status_code: int,
    detail: str,
    headers: Optional[Dict[str, Any]] = None
) -> HTTPException:
    """
    Create a standardized HTTP exception.
    
    Args:
        status_code: HTTP status code
        detail: Error detail message
        headers: Optional headers
        
    Returns:
        HTTPException: Configured exception
    """
    logger.error(f"HTTP Exception {status_code}: {detail}")
    return HTTPException(
        status_code=status_code,
        detail=detail,
        headers=headers
    )


def handle_document_error(error: Exception, document_url: str) -> HTTPException:
    """
    Handle document processing errors and convert to HTTP exceptions.
    
    Args:
        error: The original exception
        document_url: URL of the document being processed
        
    Returns:
        HTTPException: Appropriate HTTP exception
    """
    if isinstance(error, DocumentProcessingError):
        return create_http_exception(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Document processing failed: {error.message}"
        )
    elif "timeout" in str(error).lower():
        return create_http_exception(
            status.HTTP_408_REQUEST_TIMEOUT,
            "Document processing timed out"
        )
    elif "not found" in str(error).lower() or "404" in str(error):
        return create_http_exception(
            status.HTTP_404_NOT_FOUND,
            "Document not found or inaccessible"
        )
    else:
        return create_http_exception(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Internal server error during document processing"
        )


def handle_llm_error(error: Exception) -> HTTPException:
    """
    Handle LLM service errors and convert to HTTP exceptions.
    
    Args:
        error: The original exception
        
    Returns:
        HTTPException: Appropriate HTTP exception
    """
    if isinstance(error, LLMError):
        return create_http_exception(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            f"LLM service error: {error.message}"
        )
    elif "api key" in str(error).lower():
        return create_http_exception(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "LLM service configuration error"
        )
    elif "quota" in str(error).lower() or "limit" in str(error).lower():
        return create_http_exception(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "LLM service quota exceeded"
        )
    else:
        return create_http_exception(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "LLM service temporarily unavailable"
        )
