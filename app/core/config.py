"""
Configuration settings for the application.
"""
import os
from typing import Optional


class Settings:
    """Application settings."""
    
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "Intelligent Document Query-Retrieval System"
    VERSION: str = "1.0.0"
    
    # Authentication
    BEARER_TOKEN: str = os.getenv("BEARER_TOKEN", "65f486cdf26261cd0f81a72ef46050c0c6c1f5d1beb9bd68a32cb1cb1625ff1c")
    
    # LLM Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "AIzaSyAoDqgYc6XDHPp9enUtCGYsCGxjOABGZ9k")
    
    # Processing Configuration
    MAX_DOCUMENT_SIZE: int = int(os.getenv("MAX_DOCUMENT_SIZE", "50000000"))  # 50MB
    MAX_QUESTIONS: int = int(os.getenv("MAX_QUESTIONS", "20"))
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "30"))  # 30 seconds
    
    # Embedding Configuration
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    MAX_CONTEXT_LENGTH: int = int(os.getenv("MAX_CONTEXT_LENGTH", "4000"))
    SEARCH_TOP_K: int = int(os.getenv("SEARCH_TOP_K", "5"))
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @property
    def gemini_configured(self) -> bool:
        """Check if Gemini API key is configured."""
        return bool(self.GEMINI_API_KEY)


# Global settings instance
settings = Settings()
