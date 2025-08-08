"""
Document processing service for handling PDFs, DOCX, and email documents.
"""
import io
import logging
import tempfile
from typing import List, Optional
import requests
import PyPDF2
import pdfplumber
from docx import Document
from email import message_from_string
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Service for processing various document types."""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.doc', '.eml', '.msg']
    
    async def download_document(self, url: str) -> bytes:
        """Download document from URL."""
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            return response.content
        except Exception as e:
            logger.error(f"Failed to download document from {url}: {e}")
            raise Exception(f"Failed to download document: {e}")
    
    async def process_document(self, url: str) -> List[str]:
        """Process document and extract text sections."""
        try:
            # Download document
            content = await self.download_document(url)
            
            # Determine document type from URL
            url_lower = url.lower()
            if '.pdf' in url_lower:
                return await self._process_pdf(content)
            elif '.docx' in url_lower or '.doc' in url_lower:
                return await self._process_docx(content)
            elif '.eml' in url_lower or '.msg' in url_lower:
                return await self._process_email(content)
            else:
                # Try PDF first as fallback
                try:
                    return await self._process_pdf(content)
                except:
                    raise Exception("Unsupported document format")
                    
        except Exception as e:
            logger.error(f"Failed to process document: {e}")
            raise Exception(f"Document processing failed: {e}")
    
    async def _process_pdf(self, content: bytes) -> List[str]:
        """Extract text from PDF using multiple methods for robustness."""
        sections = []
        
        try:
            # Method 1: Try pdfplumber (better for complex layouts)
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_file.write(content)
                temp_file.flush()
                
                with pdfplumber.open(temp_file.name) as pdf:
                    for page_num, page in enumerate(pdf.pages, 1):
                        text = page.extract_text()
                        if text and text.strip():
                            # Split into paragraphs
                            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
                            for para in paragraphs:
                                if len(para) > 50:  # Filter out very short sections
                                    sections.append(f"[Page {page_num}] {para}")
        except Exception as e:
            logger.warning(f"pdfplumber failed, trying PyPDF2: {e}")
            
            # Method 2: Fallback to PyPDF2
            try:
                pdf_stream = io.BytesIO(content)
                pdf_reader = PyPDF2.PdfReader(pdf_stream)
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    text = page.extract_text()
                    if text and text.strip():
                        # Split into paragraphs
                        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
                        for para in paragraphs:
                            if len(para) > 50:
                                sections.append(f"[Page {page_num}] {para}")
            except Exception as e2:
                logger.error(f"Both PDF processing methods failed: {e2}")
                raise Exception("Failed to extract text from PDF")
        
        if not sections:
            raise Exception("No readable text found in PDF")
        
        return sections
    
    async def _process_docx(self, content: bytes) -> List[str]:
        """Extract text from DOCX document."""
        try:
            doc_stream = io.BytesIO(content)
            doc = Document(doc_stream)
            
            sections = []
            current_section = []
            
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    if len(text) > 100 or (current_section and len(' '.join(current_section)) > 200):
                        # Start new section or add standalone paragraph
                        if current_section:
                            sections.append(' '.join(current_section))
                            current_section = []
                        
                        if len(text) > 100:
                            sections.append(text)
                        else:
                            current_section.append(text)
                    else:
                        current_section.append(text)
            
            # Add remaining section
            if current_section:
                sections.append(' '.join(current_section))
            
            # Filter sections
            sections = [s for s in sections if len(s) > 50]
            
            if not sections:
                raise Exception("No readable text found in DOCX")
            
            return sections
            
        except Exception as e:
            logger.error(f"Failed to process DOCX: {e}")
            raise Exception(f"DOCX processing failed: {e}")
    
    async def _process_email(self, content: bytes) -> List[str]:
        """Extract text from email files."""
        try:
            email_text = content.decode('utf-8', errors='ignore')
            msg = message_from_string(email_text)
            
            sections = []
            
            # Extract subject
            subject = msg.get('Subject', '')
            if subject:
                sections.append(f"Subject: {subject}")
            
            # Extract body
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        body = part.get_payload(decode=True)
                        if body:
                            body_text = body.decode('utf-8', errors='ignore')
                            sections.append(body_text)
            else:
                body = msg.get_payload(decode=True)
                if body:
                    body_text = body.decode('utf-8', errors='ignore')
                    sections.append(body_text)
            
            # Split long sections
            final_sections = []
            for section in sections:
                if len(section) > 1000:
                    # Split into smaller chunks
                    chunks = [section[i:i+1000] for i in range(0, len(section), 800)]
                    final_sections.extend(chunks)
                else:
                    final_sections.append(section)
            
            return [s for s in final_sections if len(s.strip()) > 20]
            
        except Exception as e:
            logger.error(f"Failed to process email: {e}")
            raise Exception(f"Email processing failed: {e}")
