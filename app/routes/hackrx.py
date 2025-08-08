"""
HackRX API routes for document query processing.
"""
import logging
import time
from fastapi import APIRouter, HTTPException, Depends
from app.models import QueryRequest, QueryResponse
from app.services.query_service import QueryService
from app.core.security import verify_bearer_token

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/hackrx/run", response_model=QueryResponse)
async def run_query(
    request: QueryRequest,
    token: str = Depends(verify_bearer_token)
):
    """
    Process document queries and return answers.
    
    This endpoint:
    1. Downloads and processes the document from the provided URL
    2. Creates embeddings and builds a searchable index
    3. Uses semantic search to find relevant sections for each question
    4. Leverages Gemini 1.5 Pro to generate accurate answers
    5. Returns structured JSON responses
    """
    start_time = time.time()
    
    try:
        logger.info(f"Received query request with {len(request.questions)} questions")
        logger.info(f"Document URL: {request.documents}")
        
        # Initialize query service
        query_service = QueryService()
        
        # Process the query
        answers = await query_service.process_query_optimized(
            str(request.documents),
            request.questions
        )
        
        # Calculate processing time
        processing_time = time.time() - start_time
        logger.info(f"Query processed successfully in {processing_time:.2f} seconds")
        
        # Return response
        return QueryResponse(answers=answers)
        
    except Exception as e:
        processing_time = time.time() - start_time
        logger.error(f"Query processing failed after {processing_time:.2f} seconds: {e}")
        
        # Return error response with meaningful message
        error_answers = [f"Processing error: {str(e)}" for _ in request.questions]
        return QueryResponse(answers=error_answers)


@router.get("/hackrx/health")
async def health_check():
    """Health check endpoint for the HackRX service."""
    return {
        "status": "healthy",
        "service": "HackRX Document Query System",
        "components": {
            "document_processor": "ready",
            "embedding_service": "ready",
            "llm_service": "ready"
        }
    }


@router.post("/hackrx/test")
async def test_endpoint(token: str = Depends(verify_bearer_token)):
    """Test endpoint to verify authentication and service availability."""
    try:
        # Test basic service initialization
        query_service = QueryService()
        
        return {
            "status": "success",
            "message": "Service is ready and authenticated",
            "components": {
                "document_processor": "initialized",
                "embedding_service": "initialized", 
                "llm_service": "initialized"
            }
        }
    except Exception as e:
        logger.error(f"Test endpoint failed: {e}")
        raise HTTPException(status_code=500, detail=f"Service initialization failed: {e}")
