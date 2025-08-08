"""
LLM service using Gemini 1.5 Pro with LangChain for answering questions based on document context.
"""
import json
import logging
import os
from typing import List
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
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.1,
            max_output_tokens=1000
        )
    
    async def answer_question(self, question: str, context: str) -> str:
        """Answer a question based on the provided context."""
        try:
            system_message = SystemMessage(content="""You are an expert document analyst specializing in insurance, legal, HR, and compliance documents. 

Your task is to answer questions based on the provided document context with high accuracy and explainability.

Instructions:
1. Carefully analyze the provided context to find relevant information
2. Provide accurate, specific answers based only on the information in the context
3. If the context doesn't contain enough information, state this clearly
4. Include specific details like numbers, dates, conditions, and requirements when available
5. Explain your reasoning and cite relevant sections
6. Be concise but comprehensive

Format your response as a clear, direct answer followed by supporting details from the context.""")

            user_message = HumanMessage(content=f"""Context from document:
{context}

Question: {question}

Please provide a detailed answer based on the context above. Include specific details and cite relevant information from the context.""")

            response = self.llm.invoke([system_message, user_message])
            
            if response.content:
                logger.info(f"Generated answer for question: {question[:100]}...")
                return response.content.strip()
            else:
                logger.error("Empty response from Gemini")
                return "I cannot provide an answer based on the available context."
                
        except Exception as e:
            logger.error(f"Failed to generate answer: {e}")
            return f"Error generating answer: Unable to process the question due to technical issues."
    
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
