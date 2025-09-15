"""
Data Processing Module

This module provides utilities for cleaning and processing extracted PDF data.
"""

import re
import string
import logging
from typing import Dict, List, Tuple, Optional
import pandas as pd
import numpy as np
from collections import Counter
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import TfidfVectorizer

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('sentiment/vader_lexicon')
except LookupError:
    nltk.download('vader_lexicon')

logger = logging.getLogger(__name__)


class DataProcessor:
    """Class for processing and cleaning extracted PDF data."""
    
    def __init__(self):
        """Initialize the data processor."""
        self.stop_words = set(stopwords.words('english'))
        self.stemmer = PorterStemmer()
        
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text data."""
        if not text:
            return ""
        
        # Remove page markers
        text = re.sub(r'\n--- Page \d+ ---\n', '\n', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\"\'\/]', '', text)
        
        # Remove multiple consecutive punctuation
        text = re.sub(r'[^\w\s]{2,}', ' ', text)
        
        # Clean up spacing
        text = text.strip()
        
        return text
    
    def extract_sentences(self, text: str) -> List[str]:
        """Extract sentences from text."""
        clean_text = self.clean_text(text)
        sentences = sent_tokenize(clean_text)
        
        # Filter out very short sentences
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        return sentences
    
    def extract_keywords(self, text: str, top_n: int = 20) -> List[Tuple[str, int]]:
        """Extract keywords from text using frequency analysis."""
        clean_text = self.clean_text(text.lower())
        
        # Tokenize
        words = word_tokenize(clean_text)
        
        # Remove stopwords and short words
        words = [word for word in words if word not in self.stop_words and len(word) > 2]
        
        # Remove pure punctuation
        words = [word for word in words if not all(c in string.punctuation for c in word)]
        
        # Count frequencies
        word_freq = Counter(words)
        
        return word_freq.most_common(top_n)
    
    def extract_key_phrases(self, text: str, top_n: int = 15) -> List[Tuple[str, float]]:
        """Extract key phrases using TF-IDF."""
        sentences = self.extract_sentences(text)
        
        if len(sentences) < 2:
            return []
        
        try:
            # Use TF-IDF to find important phrases
            vectorizer = TfidfVectorizer(
                max_features=1000,
                ngram_range=(1, 3),
                stop_words='english',
                min_df=1,
                max_df=0.95
            )
            
            tfidf_matrix = vectorizer.fit_transform(sentences)
            feature_names = vectorizer.get_feature_names_out()
            
            # Get mean TF-IDF scores
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            # Create phrase-score pairs
            phrase_scores = list(zip(feature_names, mean_scores))
            
            # Sort by score and return top phrases
            phrase_scores.sort(key=lambda x: x[1], reverse=True)
            
            return phrase_scores[:top_n]
            
        except Exception as e:
            logger.warning(f"Error extracting key phrases: {e}")
            return []
    
    def extract_numerical_data(self, text: str) -> Dict:
        """Extract and analyze numerical data from text."""
        # Extract different types of numbers
        percentages = re.findall(r'\d+(?:\.\d+)?%', text)
        currencies = re.findall(r'\$[\d,]+(?:\.\d{2})?', text)
        years = re.findall(r'\b(19|20)\d{2}\b', text)
        
        # Extract general numbers
        numbers = re.findall(r'\b\d+(?:\.\d+)?\b', text)
        numbers = [float(n) for n in numbers if float(n) < 1e10]  # Filter out very large numbers
        
        # Basic statistics
        stats = {}
        if numbers:
            stats = {
                'count': len(numbers),
                'mean': np.mean(numbers),
                'median': np.median(numbers),
                'std': np.std(numbers),
                'min': min(numbers),
                'max': max(numbers)
            }
        
        return {
            'percentages': percentages,
            'currencies': currencies,
            'years': years,
            'all_numbers': numbers,
            'statistics': stats
        }
    
    def process_tables(self, tables: List[pd.DataFrame]) -> List[Dict]:
        """Process and analyze extracted tables."""
        processed_tables = []
        
        for i, table in enumerate(tables):
            if table.empty:
                continue
            
            try:
                # Basic table info
                table_info = {
                    'table_id': i + 1,
                    'name': getattr(table, 'name', f'Table_{i+1}'),
                    'shape': table.shape,
                    'columns': list(table.columns),
                    'data_types': table.dtypes.to_dict(),
                    'has_numeric_data': False,
                    'numeric_columns': [],
                    'summary_stats': {}
                }
                
                # Identify numeric columns
                numeric_cols = []
                for col in table.columns:
                    # Try to convert to numeric
                    numeric_series = pd.to_numeric(table[col], errors='coerce')
                    if not numeric_series.isna().all():
                        numeric_cols.append(col)
                        table[col] = numeric_series
                
                if numeric_cols:
                    table_info['has_numeric_data'] = True
                    table_info['numeric_columns'] = numeric_cols
                    table_info['summary_stats'] = table[numeric_cols].describe().to_dict()
                
                # Clean the table
                table_cleaned = table.dropna(how='all').fillna('')
                table_info['cleaned_table'] = table_cleaned
                
                processed_tables.append(table_info)
                
            except Exception as e:
                logger.warning(f"Error processing table {i}: {e}")
                continue
        
        return processed_tables
    
    def generate_text_summary(self, text: str) -> Dict:
        """Generate a comprehensive summary of text content."""
        clean_text = self.clean_text(text)
        sentences = self.extract_sentences(text)
        
        # Basic statistics
        char_count = len(clean_text)
        word_count = len(clean_text.split())
        sentence_count = len(sentences)
        
        # Average lengths
        avg_words_per_sentence = word_count / sentence_count if sentence_count > 0 else 0
        avg_chars_per_word = char_count / word_count if word_count > 0 else 0
        
        # Extract key information
        keywords = self.extract_keywords(text, top_n=15)
        key_phrases = self.extract_key_phrases(text, top_n=10)
        numerical_data = self.extract_numerical_data(text)
        
        return {
            'basic_stats': {
                'character_count': char_count,
                'word_count': word_count,
                'sentence_count': sentence_count,
                'avg_words_per_sentence': round(avg_words_per_sentence, 2),
                'avg_chars_per_word': round(avg_chars_per_word, 2)
            },
            'keywords': keywords,
            'key_phrases': key_phrases,
            'numerical_data': numerical_data,
            'sentences': sentences
        }
    
    def identify_document_type(self, text: str, metadata: Dict) -> str:
        """Identify the type of document based on content and metadata."""
        text_lower = text.lower()
        
        # Keywords for different document types
        financial_keywords = ['revenue', 'profit', 'loss', 'balance sheet', 'income statement', 'cash flow', 'financial']
        research_keywords = ['abstract', 'methodology', 'results', 'conclusion', 'hypothesis', 'study', 'research']
        report_keywords = ['executive summary', 'recommendations', 'findings', 'analysis', 'report']
        manual_keywords = ['instructions', 'steps', 'procedure', 'manual', 'guide', 'how to']
        
        # Count keyword occurrences
        financial_score = sum(1 for keyword in financial_keywords if keyword in text_lower)
        research_score = sum(1 for keyword in research_keywords if keyword in text_lower)
        report_score = sum(1 for keyword in report_keywords if keyword in text_lower)
        manual_score = sum(1 for keyword in manual_keywords if keyword in text_lower)
        
        # Determine document type
        scores = {
            'financial': financial_score,
            'research': research_score,
            'report': report_score,
            'manual': manual_score,
            'general': 1  # Default
        }
        
        doc_type = max(scores, key=scores.get)
        confidence = scores[doc_type] / sum(scores.values()) if sum(scores.values()) > 0 else 0
        
        return f"{doc_type} (confidence: {confidence:.2f})"


if __name__ == "__main__":
    # Example usage
    processor = DataProcessor()
    
    sample_text = """
    This is a sample financial report for Q3 2023. 
    The company achieved revenue of $2.5 million, representing a 15% increase year-over-year.
    Net profit margin improved to 8.2% compared to 6.8% in the previous quarter.
    """
    
    summary = processor.generate_text_summary(sample_text)
    print("📊 Text Summary:")
    print(f"Words: {summary['basic_stats']['word_count']}")
    print(f"Keywords: {summary['keywords'][:5]}")
    print(f"Document type: {processor.identify_document_type(sample_text, {})}")
