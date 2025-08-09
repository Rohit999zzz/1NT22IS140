"""
LLM service using Gemini 1.5 Pro with LangChain for answering questions based on document context.
"""
import json
import logging
import os
from typing import List, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage, SystemMessage
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class AnswerResponse(BaseModel):
    """Structured response for question answering."""
    answer: str
    confidence: float
    reasoning: str
    source_sections: List[str]


class LLMService:
    """Service for LLM-powered question answering."""
    
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise Exception("GEMINI_API_KEY environment variable is required")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-pro",  # Using pro model for better accuracy
            google_api_key=api_key,
            temperature=0.1,
            max_output_tokens=1024,
            top_p=0.95,
            top_k=40
        )
    
    async def answer_question(self, question: str, context: str, policy_type: Optional[str] = "general") -> str:
        """Answer a question based on the provided context with policy-specific handling."""
        try:
            # Select prompt template based on policy type
            system_prompt = self._get_policy_specific_prompt(policy_type)
            
            system_message = SystemMessage(content=system_prompt)
            
            # Enhanced user message with structured format
            user_message = HumanMessage(content=self._format_user_prompt(question, context))
            
            # Generate response with retry logic
            max_retries = 2
            for attempt in range(max_retries):
                try:
                    response = self.llm.invoke([system_message, user_message])
                    
                    if response.content:
                        answer = response.content.strip()
                        
                        # Validate answer quality
                        if self._validate_answer_quality(answer, question, context):
                            logger.info(f"Generated valid answer for question: {question[:100]}...")
                            return answer
                        elif attempt < max_retries - 1:
                            logger.warning("Low quality answer, retrying with enhanced prompt...")
                            continue
                        else:
                            logger.warning("Using best available answer after retries")
                            return answer
                            
                except Exception as e:
                    if attempt < max_retries - 1:
                        logger.warning(f"Retry attempt {attempt + 1} failed: {e}")
                        continue
                    raise
                    
            logger.error("Empty response from Gemini after all retries")
            return "I cannot provide a reliable answer based on the available information."
                
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            return "Unable to process this question due to technical issues. Please try again."
    
    def _get_policy_specific_prompt(self, policy_type: str) -> str:
        """Get policy-type specific system prompt."""
        base_prompt = """You are an expert insurance policy analyst specializing in providing accurate and specific answers from policy documents.

IMPORTANT GUIDELINES:
1. ONLY answer based on the provided context - do not make assumptions
2. Be extremely precise with numbers, limits, waiting periods, and conditions
3. If information is not in the context, clearly state that
4. Format answers in simple, direct statements
5. Avoid phrases like "I think" or "probably"
6. Include exact quotes when relevant
7. Structure complex answers with bullet points
8. Focus on EXACT policy terms - no generalizations

Remember: Accuracy is critical - only state what is explicitly mentioned in the policy document."""

        policy_specific = {
            "health": """Additional Health Insurance Guidelines:
- Be specific about waiting periods for different conditions
- Clearly state coverage limits and sub-limits
- Explain pre-existing disease coverage precisely
- Detail room rent limits and proportionate deductions
- Specify exact co-payment percentages""",
            
            "motor": """Additional Motor Insurance Guidelines:
- State exact IDV and depreciation calculations
- Clarify no-claim bonus percentages
- List specific exclusions for claims
- Detail add-on cover terms
- Specify geographical coverage limits""",
            
            "general": """Additional Guidelines:
- Focus on policy-specific terms and conditions
- List all relevant exclusions
- State coverage limits clearly
- Explain claim procedures precisely
- Detail all applicable waiting periods"""
        }
        
        return f"{base_prompt}\n\n{policy_specific.get(policy_type, policy_specific['general'])}"
    
    def _format_user_prompt(self, question: str, context: str) -> str:
        """Format the user prompt for optimal response."""
        return f"""POLICY DOCUMENT CONTEXT:
{context}

QUESTION:
{question}

REQUIRED ANSWER FORMAT:
1. Direct answer to the question
2. Specific details from policy (numbers, dates, conditions)
3. Any relevant limitations or exceptions
4. References to exact sections if available

Please provide a precise answer based solely on the above context."""
    
    def _validate_answer_quality(self, answer: str, question: str, context: str) -> bool:
        """Validate the quality of the generated answer."""
        # Check answer length
        if len(answer.split()) < 5:
            return False
            
        # Check if answer contains specific details
        has_specifics = any(char.isdigit() for char in answer) or any(term in answer.lower() for term in [
            "period", "limit", "condition", "coverage", "excluded", "included"
        ])
        
        # Check if answer is relevant to question
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        relevance = len(question_words.intersection(answer_words)) / len(question_words)
        
        # Check if answer references context
        has_context_reference = any(phrase in answer.lower() for phrase in [
            "according to", "as per", "the policy", "document states",
            "coverage includes", "policy specifies"
        ])
        
        return has_specifics and relevance > 0.3 and has_context_reference
    
    async def answer_questions_batch(self, questions: List[str], context: str) -> List[str]:
        """Answer multiple questions using the same context efficiently."""
        answers = []
        
        for question in questions:
            try:
                answer = await self.answer_question(question, context)
                answers.append(answer)
            except Exception as e:
                logger.error(f"Failed to answer question '{question}': {e}")
                answers.append("Unable to process this question due to technical issues.")
        
        return answers
    
    async def get_structured_answer(self, question: str, context: str) -> AnswerResponse:
        """Get a structured answer with confidence and reasoning."""
        try:
            system_message = SystemMessage(content="""You are an expert document analyst. Provide structured answers in JSON format with the following fields:
- answer: The direct answer to the question
- confidence: Confidence score from 0.0 to 1.0
- reasoning: Explanation of how you arrived at the answer
- source_sections: List of relevant text snippets from the context

Be accurate and cite specific information from the context.""")

            user_message = HumanMessage(content=f"""Context: {context}

Question: {question}

Provide a structured JSON response with answer, confidence, reasoning, and source_sections.""")

            response = self.llm.invoke([system_message, user_message])
            
            if response.content:
                try:
                    data = json.loads(response.content)
                    return AnswerResponse(**data)
                except json.JSONDecodeError:
                    # Fallback to simple answer if JSON parsing fails
                    return AnswerResponse(
                        answer=response.content,
                        confidence=0.8,
                        reasoning="Direct response from model",
                        source_sections=[]
                    )
            else:
                return AnswerResponse(
                    answer="Unable to process question",
                    confidence=0.0,
                    reasoning="No response generated",
                    source_sections=[]
                )
                
        except Exception as e:
            logger.error(f"Failed to get structured answer: {e}")
            return AnswerResponse(
                answer="Technical error occurred",
                confidence=0.0,
                reasoning=f"Error: {str(e)}",
                source_sections=[]
            )
