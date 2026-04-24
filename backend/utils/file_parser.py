import pdfplumber
import docx
from io import BytesIO
from typing import Union
from config.logger import logger


def extract_text_from_pdf(content: Union[bytes, BytesIO]) -> str:
    """
    Extract text from PDF file.
    
    Args:
        content: PDF file content as bytes or BytesIO object
    
    Returns:
        Extracted text string
    
    Raises:
        ValueError: If PDF is corrupted or invalid
    """
    try:
        if isinstance(content, bytes):
            content = BytesIO(content)
        
        text = ''
        with pdfplumber.open(content) as pdf:
            if not pdf.pages:
                raise ValueError("PDF has no pages")
            
            for page in pdf.pages:
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + '\n'
                except Exception as e:
                    logger.warning(f"Error extracting text from PDF page: {str(e)}")
                    continue
        
        return text.strip()
        
    except pdfplumber.exceptions.PDFException as e:
        logger.error(f"PDF parsing error: {str(e)}")
        raise ValueError(f"Invalid or corrupted PDF file: {str(e)}")
    except Exception as e:
        logger.error(f"Error extracting text from PDF: {str(e)}")
        raise ValueError(f"Error processing PDF: {str(e)}")


def extract_text_from_docx(content: Union[bytes, BytesIO]) -> str:
    """
    Extract text from DOCX file.
    
    Args:
        content: DOCX file content as bytes or BytesIO object
    
    Returns:
        Extracted text string
    
    Raises:
        ValueError: If DOCX is corrupted or invalid
    """
    try:
        if isinstance(content, bytes):
            content = BytesIO(content)
        
        document = docx.Document(content)
        
        # Extract text from paragraphs
        text = '\n'.join(p.text for p in document.paragraphs)
        
        # Extract text from tables
        for table in document.tables:
            for row in table.rows:
                row_text = ' | '.join(cell.text for cell in row.cells)
                text += '\n' + row_text
        
        return text.strip()
        
    except docx.opc.exceptions.PackageNotFoundError as e:
        logger.error(f"Invalid DOCX file: {str(e)}")
        raise ValueError("Invalid or corrupted DOCX file")
    except Exception as e:
        logger.error(f"Error extracting text from DOCX: {str(e)}")
        raise ValueError(f"Error processing DOCX: {str(e)}")


def extract_text(content: bytes, filename: str) -> str:
    """
    Extract text from resume file (PDF or DOCX).
    
    Args:
        content: File content as bytes
        filename: Original filename to determine file type
    
    Returns:
        Extracted text string
    
    Raises:
        ValueError: If file type is unsupported or content cannot be extracted
    """
    try:
        if not filename:
            raise ValueError("Filename is required to determine file type")
        
        filename_lower = filename.lower()
        
        # Detect file type by extension
        if filename_lower.endswith('.pdf'):
            logger.info(f"Parsing PDF file: {filename}")
            return extract_text_from_pdf(content)
        
        elif filename_lower.endswith(('.docx', '.doc')):
            logger.info(f"Parsing DOCX file: {filename}")
            # Note: .doc (older format) support would require python-doc2docx
            if filename_lower.endswith('.doc'):
                logger.warning(".doc format may not be fully supported, consider using .docx")
            return extract_text_from_docx(content)
        
        else:
            raise ValueError(f"Unsupported file type: {filename}. Allowed formats: PDF, DOCX")
        
    except ValueError:
        raise
    except Exception as e:
        logger.error(f"Error in extract_text: {str(e)}")
        raise ValueError(f"Error processing file: {str(e)}")

