"""
Embedding service using LangChain with Google Embeddings and FAISS for semantic search.
"""
import logging
import numpy as np
from typing import List, Tuple
import faiss
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for creating embeddings and performing semantic search."""
    
    def __init__(self):
        # Use Google's text embedding model via LangChain
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise Exception("GEMINI_API_KEY environment variable is required")
        
        self.model = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            google_api_key=api_key
        )
        self.dimension = 768  # Dimension of text-embedding-004
        self.index = None
        self.documents = []
        
    def create_embeddings(self, texts: List[str]) -> np.ndarray:
        """Create embeddings for a list of texts."""
        try:
            embeddings = self.model.embed_documents(texts)
            return np.array(embeddings).astype('float32')
        except Exception as e:
            logger.error(f"Failed to create embeddings: {e}")
            raise Exception(f"Embedding creation failed: {e}")
    
    def build_index(self, documents: List[str]) -> None:
        """Build FAISS index from documents."""
        try:
            logger.info(f"Building FAISS index for {len(documents)} documents")
            
            # Store documents
            self.documents = documents
            
            # Create embeddings
            embeddings = self.create_embeddings(documents)
            
            # Create FAISS index
            self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
            
            # Normalize embeddings for cosine similarity
            faiss.normalize_L2(embeddings)
            
            # Add embeddings to index
            self.index.add(embeddings)
            
            logger.info(f"FAISS index built successfully with {self.index.ntotal} vectors")
            
        except Exception as e:
            logger.error(f"Failed to build FAISS index: {e}")
            raise Exception(f"Index building failed: {e}")
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Search for most relevant documents."""
        if self.index is None:
            raise Exception("Index not built. Call build_index first.")
        
        try:
            # Create query embedding using embed_query method
            query_embedding = np.array([self.model.embed_query(query)]).astype('float32')
            
            # Normalize for cosine similarity
            faiss.normalize_L2(query_embedding)
            
            # Search
            scores, indices = self.index.search(query_embedding, min(top_k, len(self.documents)))
            
            # Return results with documents and scores
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < len(self.documents):  # Valid index
                    results.append((self.documents[idx], float(score)))
            
            logger.info(f"Search completed. Found {len(results)} results for query: {query[:100]}...")
            return results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise Exception(f"Search operation failed: {e}")
    
    def get_relevant_context(self, query: str, max_context_length: int = 3000) -> str:
        """Get relevant context for a query, respecting token limits."""
        try:
            # Search for relevant documents
            results = self.search(query, top_k=10)
            
            # Build context string
            context_parts = []
            current_length = 0
            
            for doc, score in results:
                # Add document if it fits in the context window
                if current_length + len(doc) < max_context_length:
                    context_parts.append(f"[Relevance: {score:.3f}] {doc}")
                    current_length += len(doc) + 50  # Add some buffer
                else:
                    # Truncate the document to fit
                    remaining_space = max_context_length - current_length - 50
                    if remaining_space > 100:  # Only add if meaningful space remains
                        truncated_doc = doc[:remaining_space] + "..."
                        context_parts.append(f"[Relevance: {score:.3f}] {truncated_doc}")
                    break
            
            context = "\n\n".join(context_parts)
            logger.info(f"Built context of {len(context)} characters from {len(context_parts)} sections")
            
            return context
            
        except Exception as e:
            logger.error(f"Failed to get relevant context: {e}")
            raise Exception(f"Context retrieval failed: {e}")
