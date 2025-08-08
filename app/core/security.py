"""
Security utilities for authentication and authorization.
"""
import logging
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends
from app.core.config import settings

logger = logging.getLogger(__name__)

# Bearer token security scheme
security = HTTPBearer()


async def verify_bearer_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Verify the Bearer token from the Authorization header.
    
    Args:
        credentials: HTTP authorization credentials containing the bearer token
        
    Returns:
        str: The verified token
        
    Raises:
        HTTPException: If token is invalid or missing
    """
    try:
        token = credentials.credentials
        
        # Verify against the expected token
        if token != settings.BEARER_TOKEN:
            logger.warning(f"Invalid bearer token attempted: {token[:20]}...")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        logger.info("Bearer token verified successfully")
        return token
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token verification failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(token: str = Depends(verify_bearer_token)) -> dict:
    """
    Get current user information from verified token.
    
    Args:
        token: Verified bearer token
        
    Returns:
        dict: User information
    """
    return {
        "authenticated": True,
        "token": token[:20] + "...",  # Truncated for security
        "permissions": ["query_documents", "access_api"]
    }
