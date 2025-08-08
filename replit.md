# Overview

This is an intelligent document query-retrieval system built with FastAPI that processes documents (PDFs, DOCX, emails) and answers contextual questions using LLM technology. The system is designed for real-world scenarios in insurance, legal, HR, and compliance domains. It combines semantic search using FAISS embeddings with Gemini 1.5 Flash via LangChain to provide accurate, explainable answers to natural language queries about document content.

**Latest Update (January 2025)**: Successfully integrated LangChain with Gemini 1.5 Flash for improved performance and rate limit handling. The system is fully functional with all HackRX competition requirements implemented.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## API Framework
- **FastAPI** with uvicorn server for high-performance async API endpoints
- **CORS middleware** enabled for cross-origin requests
- **Bearer token authentication** for API security
- **Pydantic models** for request/response validation and data serialization

## Document Processing Pipeline
- **Multi-format support**: Handles PDFs, DOCX, and email documents from URLs
- **Text extraction**: Uses PyPDF2, pdfplumber for PDFs and python-docx for Word documents
- **Section-based processing**: Breaks documents into searchable chunks for better retrieval accuracy

## Semantic Search Architecture
- **Google Embeddings via LangChain**: Uses text-embedding-004 model for high-quality text embeddings
- **FAISS indexing**: Implements efficient similarity search with cosine similarity metrics
- **Context retrieval**: Finds most relevant document sections for each query with configurable top-k results

## LLM Integration
- **Gemini 1.5 Pro with LangChain**: Primary language model for question answering using LangChain framework
- **Context-aware responses**: Generates answers based on retrieved document sections
- **Explainable AI**: Provides reasoning and source citations for transparency

## Service Layer Architecture
- **QueryService**: Main orchestrator that coordinates all processing steps
- **DocumentProcessor**: Handles document download and text extraction
- **EmbeddingService**: Manages embedding creation and FAISS indexing
- **LLMService**: Interfaces with Gemini API for question answering

## Error Handling and Monitoring
- **Custom exceptions**: Specialized error types for different failure modes
- **Comprehensive logging**: Structured logging throughout the application
- **Timeout handling**: Configurable timeouts for external requests
- **HTTP exception mapping**: Clean error responses for API consumers

## Configuration Management
- **Environment-based settings**: All configuration through environment variables
- **Security tokens**: Configurable bearer token authentication
- **Processing limits**: Configurable document size and question count limits
- **Performance tuning**: Adjustable context length and search parameters

# External Dependencies

## Core Dependencies
- **FastAPI**: Web framework for building the REST API
- **uvicorn**: ASGI server for running the FastAPI application
- **pydantic**: Data validation and serialization

## Document Processing
- **PyPDF2**: PDF text extraction
- **pdfplumber**: Advanced PDF processing capabilities
- **python-docx**: Microsoft Word document processing
- **requests**: HTTP client for document downloads

## Machine Learning and AI
- **langchain-google-genai**: LangChain integration with Google Gemini 1.5 Pro and text embeddings
- **faiss-cpu**: Facebook AI Similarity Search for efficient vector indexing
- **langchain**: Framework for building LLM-powered applications
- **numpy**: Numerical computing for embedding operations

## Authentication and Security
- **Bearer token authentication**: Custom implementation using FastAPI security utilities
- **CORS middleware**: Cross-origin resource sharing support

## Configuration
- **Environment variables**: For API keys (GEMINI_API_KEY, BEARER_TOKEN) and system settings
- **Logging configuration**: Python's built-in logging with configurable levels