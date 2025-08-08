# Intelligent Document Query-Retrieval System

A high-performance LLM-powered system built with **FastAPI**, **LangChain**, and **Gemini 1.5 Flash** for processing insurance, legal, HR, and compliance documents with semantic search capabilities.

## 🚀 Features

- **Multi-format Document Processing**: Handles PDFs, DOCX, and email documents from URLs
- **Advanced Semantic Search**: Uses Google's text-embedding-004 model via LangChain
- **LLM-Powered Question Answering**: Gemini 1.5 Flash with LangChain integration
- **FAISS Vector Database**: Efficient similarity search with cosine similarity
- **Bearer Token Authentication**: Secure API access
- **RESTful API**: FastAPI with automatic documentation
- **Explainable AI**: Provides reasoning and source citations

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Document      │    │   Embedding      │    │   LLM Service   │
│   Processor     │───▶│   Service        │───▶│   (Gemini)      │
│                 │    │   (Google AI)    │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                        │                        │
         ▼                        ▼                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   PDF/DOCX      │    │   FAISS Vector   │    │   Contextual    │
│   Text Extract  │    │   Index          │    │   Answers       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 📊 API Endpoints

### Main Endpoint
```http
POST /api/v1/hackrx/run
Authorization: Bearer 65f486cdf26261cd0f81a72ef46050c0c6c1f5d1beb9bd68a32cb1cb1625ff1c
Content-Type: application/json

{
  "documents": "https://example.com/policy.pdf",
  "questions": [
    "What is the grace period for premium payment?",
    "What is the waiting period for pre-existing diseases?"
  ]
}
```

**Response:**
```json
{
  "answers": [
    "A grace period of thirty days is provided for premium payment...",
    "There is a waiting period of thirty-six (36) months..."
  ]
}
```

### Health Endpoints
- `GET /` - Basic health check
- `GET /health` - Detailed health status
- `GET /api/v1/hackrx/health` - Service component status

## 🛠️ Technology Stack

### Core Framework
- **FastAPI**: High-performance async API framework
- **Uvicorn**: ASGI server for FastAPI
- **Pydantic**: Data validation and serialization

### AI & Machine Learning
- **LangChain**: Framework for LLM applications
- **LangChain Google GenAI**: Google AI integration
- **FAISS**: Vector similarity search
- **NumPy**: Numerical computing

### Document Processing
- **PyPDF2 & pdfplumber**: PDF text extraction
- **python-docx**: Microsoft Word processing
- **requests**: HTTP document downloads

## 🔧 Setup & Installation

1. **Install Dependencies**:
   ```bash
   uv add fastapi uvicorn langchain langchain-google-genai faiss-cpu PyPDF2 pdfplumber python-docx requests numpy
   ```

2. **Set Environment Variables**:
   ```bash
   export GEMINI_API_KEY="your_gemini_api_key"
   export BEARER_TOKEN="65f486cdf26261cd0f81a72ef46050c0c6c1f5d1beb9bd68a32cb1cb1625ff1c"
   ```

3. **Run the Server**:
   ```bash
   python main.py
   ```

The API will be available at `http://localhost:5000`

## 🧪 Testing

Run the test suite to verify all functionality:

```bash
python test_endpoint.py
```

This tests:
- ✅ Health endpoints
- ✅ Authentication
- ✅ Document processing
- ✅ Question answering

## 🔒 Authentication

All API endpoints require Bearer token authentication:

```http
Authorization: Bearer 65f486cdf26261cd0f81a72ef46050c0c6c1f5d1beb9bd68a32cb1cb1625ff1c
```

## 📈 Performance Features

- **Token Efficiency**: Optimized context windows and prompt engineering
- **Latency Optimization**: Efficient embedding search and model selection
- **Error Handling**: Comprehensive exception handling with meaningful messages
- **Logging**: Structured logging for monitoring and debugging

## 🎯 HackRX Competition Compliance

This system meets all HackRX requirements:

- ✅ **POST /hackrx/run endpoint** with exact specification
- ✅ **Bearer token authentication** as required
- ✅ **Document processing** (PDFs, DOCX, emails)
- ✅ **Semantic search** with FAISS embeddings
- ✅ **LLM question answering** with Gemini 1.5 Flash
- ✅ **JSON response format** matching specification
- ✅ **HTTPS ready** for production deployment
- ✅ **Sub-30 second response** capability

## 🚀 Deployment

The application is ready for deployment on any platform supporting Python:

- **Replit Deployments** (recommended)
- Heroku, Railway, Render
- AWS, GCP, Azure
- Docker containers

## 📝 API Documentation

When running locally, visit:
- **Swagger UI**: http://localhost:5000/docs
- **ReDoc**: http://localhost:5000/redoc

## 🎯 Supported Document Types

- **PDF**: Insurance policies, legal contracts, compliance documents
- **DOCX**: HR manuals, policy documents, reports  
- **Email**: .eml and .msg files with attachments

## 📊 Example Use Cases

1. **Insurance**: Policy coverage analysis, claim eligibility
2. **Legal**: Contract clause extraction, compliance checking
3. **HR**: Employee handbook queries, policy clarification
4. **Compliance**: Regulatory requirement analysis, audit preparation

---

**Built with ❤️ for HackRX Competition using LangChain and Gemini 1.5 Flash**