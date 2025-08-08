"""
Main query service that orchestrates document processing, embedding, and LLM services.
"""
import logging
import asyncio
from typing import List
from app.services.document_processor import DocumentProcessor
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService

logger = logging.getLogger(__name__)


class QueryService:
    """Main service for processing document queries."""
    
    def __init__(self):
        self.document_processor = DocumentProcessor()
        self.embedding_service = EmbeddingService()
        self.llm_service = LLMService()
    
    async def process_query(self, document_url: str, questions: List[str]) -> List[str]:
        """Process a complete query: download, embed, search, and answer."""
        try:
            logger.info(f"Processing query with {len(questions)} questions for document: {document_url}")
            
            # Step 1: Process document
            logger.info("Step 1: Processing document...")
            document_sections = await self.document_processor.process_document(document_url)
            logger.info(f"Extracted {len(document_sections)} sections from document")
            
            # Step 2: Build embedding index
            logger.info("Step 2: Building embedding index...")
            self.embedding_service.build_index(document_sections)
            
            # Step 3: Answer questions
            logger.info("Step 3: Answering questions...")
            answers = []
            
            for i, question in enumerate(questions, 1):
                try:
                    logger.info(f"Processing question {i}/{len(questions)}: {question[:100]}...")
                    
                    # Get relevant context for this question
                    context = self.embedding_service.get_relevant_context(question, max_context_length=4000)
                    
                    # Generate answer using LLM
                    answer = await self.llm_service.answer_question(question, context)
                    answers.append(answer)
                    
                    logger.info(f"Generated answer for question {i}")
                    
                except Exception as e:
                    logger.error(f"Failed to process question {i}: {e}")
                    answers.append("Unable to process this question due to technical issues.")
            
            logger.info(f"Successfully processed {len(answers)} questions")
            return answers
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            raise Exception(f"Failed to process query: {e}")
    
    async def process_query_optimized(self, document_url: str, questions: List[str]) -> List[str]:
        """Optimized version with batch processing and shared context."""
        try:
            logger.info(f"Processing optimized query with {len(questions)} questions")
            
            # Step 1: Process document
            document_sections = await self.document_processor.process_document(document_url)
            logger.info(f"Extracted {len(document_sections)} sections")
            
            # Step 2: Build embedding index
            self.embedding_service.build_index(document_sections)
            
            # Step 3: Get comprehensive context by combining all questions
            combined_query = " ".join(questions[:3])  # Use first 3 questions for context
            main_context = self.embedding_service.get_relevant_context(combined_query, max_context_length=5000)
            
            # Step 4: Process questions with individual context enhancement
            answers = []
            for question in questions:
                try:
                    # Get question-specific context
                    specific_context = self.embedding_service.get_relevant_context(question, max_context_length=3000)
                    
                    # Use the more relevant context (specific vs main)
                    context = specific_context if len(specific_context) > len(main_context) * 0.7 else main_context
                    
                    # Generate answer
                    answer = await self.llm_service.answer_question(question, context)
                    answers.append(answer)
                    
                except Exception as e:
                    logger.error(f"Failed to process question: {e}")
                    answers.append("Unable to process this question.")
            
            return answers
            
        except Exception as e:
            logger.error(f"Optimized query processing failed: {e}")
            raise Exception(f"Failed to process query: {e}")
