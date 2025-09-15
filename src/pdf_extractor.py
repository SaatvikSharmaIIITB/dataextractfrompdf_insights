"""
PDF Text Extraction Module

This module provides utilities to extract text and data from PDF files
using multiple libraries for robust extraction.
"""

import os
import re
import logging
from typing import Dict, List, Optional, Tuple
import PyPDF2
import pdfplumber
import pandas as pd

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PDFExtractor:
    """Class for extracting text and data from PDF files."""
    
    def __init__(self, pdf_path: str):
        """Initialize the PDF extractor with a PDF file path."""
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        self.pdf_path = pdf_path
        self.text_content = ""
        self.metadata = {}
        self.tables = []
        
    def extract_text_pypdf2(self) -> str:
        """Extract text using PyPDF2 library."""
        try:
            with open(self.pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                # Extract metadata
                if pdf_reader.metadata:
                    self.metadata = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'pages': len(pdf_reader.pages)
                    }
                
                # Extract text from all pages
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                    except Exception as e:
                        logger.warning(f"Could not extract text from page {page_num + 1}: {e}")
                
                return text
                
        except Exception as e:
            logger.error(f"Error extracting text with PyPDF2: {e}")
            return ""
    
    def extract_text_pdfplumber(self) -> str:
        """Extract text using pdfplumber library (better for structured documents)."""
        try:
            text = ""
            with pdfplumber.open(self.pdf_path) as pdf:
                self.metadata['pages'] = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                    except Exception as e:
                        logger.warning(f"Could not extract text from page {page_num + 1}: {e}")
                
            return text
            
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {e}")
            return ""
    
    def extract_tables(self) -> List[pd.DataFrame]:
        """Extract tables from PDF using pdfplumber."""
        tables = []
        
        try:
            with pdfplumber.open(self.pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    try:
                        page_tables = page.extract_tables()
                        for table_num, table in enumerate(page_tables):
                            if table and len(table) > 1:  # Ensure table has data
                                df = pd.DataFrame(table[1:], columns=table[0])
                                df.name = f"Page_{page_num + 1}_Table_{table_num + 1}"
                                tables.append(df)
                                logger.info(f"Extracted table from page {page_num + 1}")
                    except Exception as e:
                        logger.warning(f"Could not extract tables from page {page_num + 1}: {e}")
                        
        except Exception as e:
            logger.error(f"Error extracting tables: {e}")
        
        self.tables = tables
        return tables
    
    def extract_all(self) -> Dict:
        """Extract all content from PDF: text, tables, and metadata."""
        logger.info(f"Extracting content from: {self.pdf_path}")
        
        # Try pdfplumber first, then fallback to PyPDF2
        text_pdfplumber = self.extract_text_pdfplumber()
        text_pypdf2 = self.extract_text_pypdf2()
        
        # Use the longer text extraction (usually more complete)
        if len(text_pdfplumber) > len(text_pypdf2):
            self.text_content = text_pdfplumber
            extraction_method = "pdfplumber"
        else:
            self.text_content = text_pypdf2
            extraction_method = "PyPDF2"
        
        # Extract tables
        tables = self.extract_tables()
        
        logger.info(f"Extraction complete using {extraction_method}")
        logger.info(f"Extracted {len(self.text_content)} characters of text")
        logger.info(f"Extracted {len(tables)} tables")
        
        return {
            'text': self.text_content,
            'tables': tables,
            'metadata': self.metadata,
            'extraction_method': extraction_method,
            'file_path': self.pdf_path
        }
    
    def save_extracted_text(self, output_path: str) -> None:
        """Save extracted text to a file."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(self.text_content)
            logger.info(f"Text saved to: {output_path}")
        except Exception as e:
            logger.error(f"Error saving text: {e}")
    
    def save_tables_to_excel(self, output_path: str) -> None:
        """Save extracted tables to Excel file."""
        if not self.tables:
            logger.warning("No tables to save")
            return
        
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                for i, table in enumerate(self.tables):
                    sheet_name = getattr(table, 'name', f'Table_{i+1}')
                    table.to_excel(writer, sheet_name=sheet_name, index=False)
            
            logger.info(f"Tables saved to: {output_path}")
        except Exception as e:
            logger.error(f"Error saving tables: {e}")


def extract_numbers_from_text(text: str) -> List[float]:
    """Extract numerical values from text."""
    # Pattern to match numbers (including decimals, percentages, currencies)
    number_pattern = r'[\$]?[\d,]+\.?\d*[%]?'
    numbers = re.findall(number_pattern, text)
    
    # Clean and convert to float
    cleaned_numbers = []
    for num in numbers:
        cleaned = re.sub(r'[\$,%]', '', num)
        try:
            cleaned_numbers.append(float(cleaned))
        except ValueError:
            continue
    
    return cleaned_numbers


def extract_dates_from_text(text: str) -> List[str]:
    """Extract dates from text."""
    # Common date patterns
    date_patterns = [
        r'\b\d{1,2}/\d{1,2}/\d{4}\b',  # MM/DD/YYYY
        r'\b\d{1,2}-\d{1,2}-\d{4}\b',  # MM-DD-YYYY
        r'\b\d{4}-\d{1,2}-\d{1,2}\b',  # YYYY-MM-DD
        r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}, \d{4}\b'  # Month DD, YYYY
    ]
    
    dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        dates.extend(matches)
    
    return dates


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) != 2:
        print("Usage: python pdf_extractor.py <pdf_file_path>")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    try:
        extractor = PDFExtractor(pdf_path)
        result = extractor.extract_all()
        
        # Save results
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        
        # Save text
        text_output = f"data/processed/{base_name}_extracted_text.txt"
        extractor.save_extracted_text(text_output)
        
        # Save tables if any
        if result['tables']:
            table_output = f"data/processed/{base_name}_tables.xlsx"
            extractor.save_tables_to_excel(table_output)
        
        print(f"✅ Extraction complete!")
        print(f"📄 Text: {len(result['text'])} characters")
        print(f"📊 Tables: {len(result['tables'])} found")
        print(f"📋 Metadata: {result['metadata']}")
        
    except Exception as e:
        logger.error(f"Error processing PDF: {e}")
        sys.exit(1)
