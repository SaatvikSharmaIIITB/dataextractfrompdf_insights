"""
Text Summarization Module

This module provides utilities for generating summaries from extracted PDF text.
"""

import logging
from typing import Dict, List, Optional, Tuple
import re
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import textstat

logger = logging.getLogger(__name__)


class TextSummarizer:
    """Class for generating summaries from text content."""
    
    def __init__(self):
        """Initialize the text summarizer."""
        try:
            self.stop_words = set(stopwords.words('english'))
        except LookupError:
            nltk.download('stopwords')
            self.stop_words = set(stopwords.words('english'))
        
        self.stemmer = PorterStemmer()
    
    def clean_sentence(self, sentence: str) -> str:
        """Clean and preprocess a sentence."""
        # Remove extra whitespace
        sentence = re.sub(r'\s+', ' ', sentence)
        
        # Remove special characters
        sentence = re.sub(r'[^\w\s\.\,\!\?\;\:]', '', sentence)
        
        return sentence.strip()
    
    def score_sentences(self, sentences: List[str]) -> List[Tuple[str, float]]:
        """Score sentences based on various factors."""
        if not sentences or len(sentences) < 2:
            return []
        
        # Clean sentences
        clean_sentences = [self.clean_sentence(s) for s in sentences]
        
        try:
            # TF-IDF scoring
            vectorizer = TfidfVectorizer(stop_words='english', lowercase=True)
            tfidf_matrix = vectorizer.fit_transform(clean_sentences)
            
            # Calculate sentence scores based on TF-IDF
            sentence_scores = np.mean(tfidf_matrix.toarray(), axis=1)
            
            # Additional scoring factors
            scored_sentences = []
            
            for i, (sentence, score) in enumerate(zip(sentences, sentence_scores)):
                additional_score = 0
                
                # Length factor (prefer medium-length sentences)
                words = word_tokenize(sentence.lower())
                if 10 <= len(words) <= 30:
                    additional_score += 0.1
                
                # Position factor (first and last sentences slightly preferred)
                if i == 0 or i == len(sentences) - 1:
                    additional_score += 0.05
                
                # Numerical data factor
                if re.search(r'\d+', sentence):
                    additional_score += 0.1
                
                # Question factor
                if '?' in sentence:
                    additional_score += 0.05
                
                # Keyword factor (look for important words)
                important_words = ['important', 'significant', 'key', 'main', 
                                 'primary', 'conclusion', 'result', 'finding']
                for word in important_words:
                    if word in sentence.lower():
                        additional_score += 0.1
                        break
                
                final_score = score + additional_score
                scored_sentences.append((sentence, final_score))
            
            return scored_sentences
            
        except Exception as e:
            logger.warning(f"Error scoring sentences: {e}")
            # Fallback: simple length-based scoring
            return [(s, len(word_tokenize(s))) for s in sentences]
    
    def extractive_summary(self, text: str, num_sentences: int = 5) -> str:
        """Create extractive summary by selecting top sentences."""
        sentences = sent_tokenize(text)
        
        if len(sentences) <= num_sentences:
            return text
        
        # Score sentences
        scored_sentences = self.score_sentences(sentences)
        
        # Sort by score and take top sentences
        top_sentences = sorted(scored_sentences, key=lambda x: x[1], reverse=True)[:num_sentences]
        
        # Sort by original order
        original_order = []
        for sentence, score in top_sentences:
            original_index = sentences.index(sentence)
            original_order.append((original_index, sentence))
        
        original_order.sort(key=lambda x: x[0])
        
        # Create summary
        summary = ' '.join([sentence for _, sentence in original_order])
        
        return summary
    
    def keyword_based_summary(self, text: str, keywords: List[str], 
                            num_sentences: int = 5) -> str:
        """Create summary based on specific keywords."""
        sentences = sent_tokenize(text)
        
        if not keywords:
            return self.extractive_summary(text, num_sentences)
        
        # Score sentences based on keyword presence
        keyword_scores = []
        
        for sentence in sentences:
            score = 0
            sentence_lower = sentence.lower()
            
            for keyword in keywords:
                if keyword.lower() in sentence_lower:
                    score += 1
            
            keyword_scores.append((sentence, score))
        
        # Sort by keyword score
        keyword_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Take top sentences with keywords
        selected_sentences = []
        for sentence, score in keyword_scores:
            if score > 0 and len(selected_sentences) < num_sentences:
                selected_sentences.append(sentence)
        
        # If not enough sentences with keywords, fill with top general sentences
        if len(selected_sentences) < num_sentences:
            remaining_sentences = [s for s in sentences if s not in selected_sentences]
            scored_remaining = self.score_sentences(remaining_sentences)
            scored_remaining.sort(key=lambda x: x[1], reverse=True)
            
            needed = num_sentences - len(selected_sentences)
            for sentence, _ in scored_remaining[:needed]:
                selected_sentences.append(sentence)
        
        # Sort by original order
        original_order = []
        for sentence in selected_sentences:
            original_index = sentences.index(sentence)
            original_order.append((original_index, sentence))
        
        original_order.sort(key=lambda x: x[0])
        
        return ' '.join([sentence for _, sentence in original_order])
    
    def generate_bullet_points(self, text: str, num_points: int = 8) -> List[str]:
        """Generate bullet point summary."""
        sentences = sent_tokenize(text)
        
        if len(sentences) <= num_points:
            return sentences
        
        # Score and select sentences
        scored_sentences = self.score_sentences(sentences)
        top_sentences = sorted(scored_sentences, key=lambda x: x[1], reverse=True)[:num_points]
        
        # Create concise bullet points
        bullet_points = []
        for sentence, _ in top_sentences:
            # Simplify sentence for bullet point
            bullet = sentence.strip()
            
            # Remove redundant phrases
            bullet = re.sub(r'^(In addition|Furthermore|Moreover|Additionally),?\s*', '', bullet)
            bullet = re.sub(r'^(It is|This is|That is)\s+', '', bullet)
            
            # Ensure it ends properly
            if not bullet.endswith(('.', '!', '?')):
                bullet += '.'
            
            bullet_points.append(bullet)
        
        return bullet_points
    
    def analyze_readability(self, text: str) -> Dict:
        """Analyze text readability using various metrics."""
        try:
            readability_scores = {
                'flesch_kincaid_grade': textstat.flesch_kincaid().grade(text),
                'flesch_reading_ease': textstat.flesch_reading_ease(text),
                'gunning_fog': textstat.gunning_fog(text),
                'automated_readability_index': textstat.automated_readability_index(text),
                'coleman_liau_index': textstat.coleman_liau_index(text),
                'avg_sentence_length': textstat.avg_sentence_length(text),
                'avg_syllables_per_word': textstat.avg_syllables_per_word(text)
            }
            
            # Interpret scores
            if readability_scores['flesch_reading_ease'] >= 70:
                reading_level = "Easy"
            elif readability_scores['flesch_reading_ease'] >= 50:
                reading_level = "Moderate"
            else:
                reading_level = "Difficult"
            
            readability_scores['reading_level'] = reading_level
            
            return readability_scores
            
        except Exception as e:
            logger.warning(f"Error analyzing readability: {e}")
            return {'error': str(e)}
    
    def generate_executive_summary(self, text: str, metadata: Dict = None) -> Dict:
        """Generate a comprehensive executive summary."""
        sentences = sent_tokenize(text)
        
        # Basic text statistics
        word_count = len(word_tokenize(text))
        sentence_count = len(sentences)
        
        # Generate different types of summaries
        short_summary = self.extractive_summary(text, num_sentences=3)
        medium_summary = self.extractive_summary(text, num_sentences=5)
        long_summary = self.extractive_summary(text, num_sentences=8)
        
        # Generate bullet points
        key_points = self.generate_bullet_points(text, num_points=6)
        
        # Readability analysis
        readability = self.analyze_readability(text)
        
        # Extract key statistics
        numbers = re.findall(r'\b\d+(?:\.\d+)?(?:%|\$|[Kk]|[Mm]|[Bb])?\b', text)
        percentages = re.findall(r'\d+(?:\.\d+)?%', text)
        
        # Key themes (most frequent non-stop words)
        words = word_tokenize(text.lower())
        content_words = [word for word in words if word.isalpha() and 
                        word not in self.stop_words and len(word) > 3]
        top_themes = Counter(content_words).most_common(8)
        
        executive_summary = {
            'document_info': {
                'word_count': word_count,
                'sentence_count': sentence_count,
                'estimated_reading_time_minutes': round(word_count / 200, 1),  # Average reading speed
                'metadata': metadata or {}
            },
            'summaries': {
                'short': short_summary,
                'medium': medium_summary,
                'long': long_summary
            },
            'key_points': key_points,
            'key_statistics': {
                'numerical_values_found': len(numbers),
                'percentages_found': len(percentages),
                'sample_numbers': numbers[:10],  # First 10 numbers found
                'sample_percentages': percentages[:5]  # First 5 percentages
            },
            'key_themes': [theme for theme, count in top_themes],
            'readability': readability
        }
        
        return executive_summary
    
    def generate_insights(self, text: str, numerical_data: Dict = None) -> List[str]:
        """Generate insights based on text content and numerical data."""
        insights = []
        
        # Text-based insights
        sentences = sent_tokenize(text)
        word_count = len(word_tokenize(text))
        
        # Document length insight
        if word_count > 5000:
            insights.append(f"📄 This is a comprehensive document with {word_count:,} words, indicating detailed coverage of the topic.")
        elif word_count < 500:
            insights.append(f"📄 This is a brief document with {word_count} words, providing a concise overview.")
        
        # Readability insight
        readability = self.analyze_readability(text)
        if 'reading_level' in readability:
            insights.append(f"📖 The document has a {readability['reading_level'].lower()} reading level.")
        
        # Numerical insights
        if numerical_data:
            numbers = numerical_data.get('all_numbers', [])
            if numbers:
                if len(numbers) > 20:
                    insights.append(f"📊 The document is data-rich with {len(numbers)} numerical values, suggesting quantitative analysis.")
                
                # Range insights
                if len(numbers) > 1:
                    number_range = max(numbers) - min(numbers)
                    if number_range > 1000:
                        insights.append("📈 The document contains numbers spanning a wide range, indicating diverse metrics or scales.")
            
            percentages = numerical_data.get('percentages', [])
            if len(percentages) > 5:
                insights.append(f"📉 Contains {len(percentages)} percentage values, suggesting comparative or performance data.")
        
        # Content type insights
        text_lower = text.lower()
        if any(word in text_lower for word in ['quarterly', 'annual', 'revenue', 'profit']):
            insights.append("💼 Content appears to be business/financial in nature.")
        
        if any(word in text_lower for word in ['study', 'research', 'methodology', 'hypothesis']):
            insights.append("🔬 Content appears to be research or academic in nature.")
        
        if any(word in text_lower for word in ['recommendation', 'conclusion', 'summary']):
            insights.append("📋 Document contains recommendations or conclusions, suggesting it's a report or analysis.")
        
        return insights


if __name__ == "__main__":
    # Example usage
    summarizer = TextSummarizer()
    
    sample_text = """
    This quarterly financial report presents the company's performance for Q3 2023. 
    Revenue increased by 15% to $2.5 million compared to the previous quarter. 
    The growth was primarily driven by strong sales in the technology sector. 
    Operating expenses remained controlled at 8.2% of revenue. 
    Net profit margin improved significantly from 6.8% to 8.2%. 
    The company expects continued growth in Q4 2023 based on current market trends.
    Management recommends expanding the technology division to capitalize on market opportunities.
    """
    
    # Generate executive summary
    summary = summarizer.generate_executive_summary(sample_text)
    
    print("📊 Executive Summary Generated:")
    print(f"Word Count: {summary['document_info']['word_count']}")
    print(f"Short Summary: {summary['summaries']['short']}")
    print(f"Key Points: {summary['key_points'][:3]}")
    print(f"Key Themes: {summary['key_themes'][:5]}")
