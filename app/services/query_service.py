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
    
    async def process_query_optimized(self, document_url: str, questions: List[str]) -> List[str]:
        """Optimized version with improved context handling and answer generation."""
        try:
            logger.info(f"Processing optimized query with {len(questions)} questions")
            
            # Step 1: Process document with enhanced granularity
            document_sections = await self.document_processor.process_document(document_url)
            logger.info(f"Extracted {len(document_sections)} sections")
            
            # Step 2: Build embedding index with metadata
            self.embedding_service.build_index(document_sections)
            
            # Step 3: Process each question with enhanced context
            answers = []
            for question in questions:
                try:
                    # Get primary context focused on the exact question
                    primary_context = self.embedding_service.get_relevant_context(
                        question,
                        max_context_length=3000,
                        top_k=5  # Get top 5 most relevant sections
                    )
                    
                    # Get secondary context for related information
                    broader_query = self._expand_question(question)
                    secondary_context = self.embedding_service.get_relevant_context(
                        broader_query,
                        max_context_length=2000,
                        top_k=3  # Get top 3 related sections
                    )
                    
                    # Combine contexts with clear separation
                    combined_context = self._format_context(primary_context, secondary_context)
                    
                    # Generate answer with structured output
                    answer = await self.llm_service.answer_question(
                        question=question,
                        context=combined_context,
                        policy_type=self._detect_policy_type(document_url)
                    )
                    
                    # Post-process answer for accuracy and formatting
                    processed_answer = self._post_process_answer(answer)
                    answers.append(processed_answer)
                    
                except Exception as e:
                    logger.error(f"Failed to process question: {e}")
                    answers.append("Unable to process this question. Please ensure the question is related to the provided policy document.")
            
            return answers
            
        except Exception as e:
            logger.error(f"Optimized query processing failed: {e}")
            raise Exception(f"Failed to process query: {e}")
    
    def _expand_question(self, question: str) -> str:
        """Expand question to capture related context."""
        # Add related terms and broader context
        keywords = {
            "premium": "premium payment grace period duration",
            "waiting period": "waiting period duration conditions exclusions",
            "claim": "claim process documentation settlement",
            "cover": "coverage inclusions exclusions conditions",
            "limit": "limits sub-limits conditions",
            "hospital": "hospital definition nursing staff facilities",
            "treatment": "treatment procedures coverage exclusions",
            "policy": "policy terms conditions coverage",
            "pre-existing": "pre-existing diseases conditions waiting period",
            "maternity": "maternity coverage conditions waiting period"
        }
        
        expanded = question
        for key, expansion in keywords.items():
            if key.lower() in question.lower():
                expanded += f" {expansion}"
        return expanded
    
    def _format_context(self, primary_context: str, secondary_context: str) -> str:
        """Format context for optimal LLM processing."""
        return f"""Primary Relevant Information:
{primary_context}

Additional Related Information:
{secondary_context}"""
    
    def _detect_policy_type(self, document_url: str) -> str:
        """Detect type of policy from document URL or content."""
        url_lower = document_url.lower()
        if "arogya" in url_lower:
            return "health"
        elif "motor" in url_lower or "vehicle" in url_lower:
            return "motor"
        return "general"
    
    def _post_process_answer(self, answer: str) -> str:
        """Post-process answer for accuracy and formatting."""
        # Remove any uncertainty phrases if answer is definitive
        uncertainty_phrases = [
            "I think", "probably", "might be", "could be",
            "I believe", "possibly", "maybe", "perhaps"
        ]
        
        processed = answer
        if any(phrase in processed.lower() for phrase in [
            "according to the policy",
            "as per the document",
            "the policy states",
            "as mentioned in"
        ]):
            for phrase in uncertainty_phrases:
                processed = processed.replace(phrase, "")
        
        # Ensure answer starts with a clear statement
        if processed.startswith("Based on") or processed.startswith("According to"):
            try:
                # Try to extract the main answer after the prefix
                main_answer = processed.split(":", 1)[1].strip()
                processed = main_answer
            except:
                pass
        
        return processed.strip()
