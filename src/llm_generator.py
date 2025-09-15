"""
LLM Integration Module

This module provides integration with Google Generative AI (Gemini) for 
generating enhanced reports and insights from PDF analysis.
"""

import os
import logging
from typing import Dict, List, Optional, Any
import json
from dotenv import load_dotenv

try:
    import google.generativeai as genai
    GOOGLE_AI_AVAILABLE = True
except ImportError:
    GOOGLE_AI_AVAILABLE = False
    print("⚠️ Google Generative AI not available. Install with: pip install google-generativeai")

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class LLMReportGenerator:
    """Class for generating enhanced reports using LLM."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the LLM report generator."""
        self.api_key = api_key or os.getenv('GOOGLE_API_KEY')
        self.model = None
        
        if not GOOGLE_AI_AVAILABLE:
            logger.error("Google Generative AI library not available")
            return
        
        if not self.api_key:
            logger.warning("No Google API key provided. LLM features will be disabled.")
            return
        
        try:
            # Configure Google AI
            genai.configure(api_key=self.api_key)
            
            # Initialize the model
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info("✅ Google Generative AI initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Google AI: {e}")
            self.model = None
    
    def is_available(self) -> bool:
        """Check if LLM is available for use."""
        return self.model is not None
    
    def generate_executive_summary(self, analysis_data: Dict) -> str:
        """Generate an enhanced executive summary using LLM."""
        if not self.is_available():
            return self._fallback_executive_summary(analysis_data)
        
        try:
            # Prepare the prompt with analysis data
            prompt = self._create_executive_summary_prompt(analysis_data)
            
            # Generate response
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return response.text.strip()
            else:
                logger.warning("Empty response from LLM, using fallback")
                return self._fallback_executive_summary(analysis_data)
                
        except Exception as e:
            logger.error(f"Error generating executive summary: {e}")
            return self._fallback_executive_summary(analysis_data)
    
    def generate_insights_report(self, analysis_data: Dict) -> str:
        """Generate detailed insights report using LLM."""
        if not self.is_available():
            return self._fallback_insights_report(analysis_data)
        
        try:
            prompt = self._create_insights_prompt(analysis_data)
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return response.text.strip()
            else:
                return self._fallback_insights_report(analysis_data)
                
        except Exception as e:
            logger.error(f"Error generating insights report: {e}")
            return self._fallback_insights_report(analysis_data)
    
    def generate_recommendations(self, analysis_data: Dict) -> List[str]:
        """Generate actionable recommendations using LLM."""
        if not self.is_available():
            return self._fallback_recommendations(analysis_data)
        
        try:
            prompt = self._create_recommendations_prompt(analysis_data)
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                # Parse recommendations from response
                recommendations = self._parse_recommendations(response.text)
                return recommendations if recommendations else self._fallback_recommendations(analysis_data)
            else:
                return self._fallback_recommendations(analysis_data)
                
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return self._fallback_recommendations(analysis_data)
    
    def generate_document_classification(self, text_content: str, keywords: List[str]) -> Dict:
        """Enhanced document classification using LLM."""
        if not self.is_available():
            return self._fallback_classification(text_content, keywords)
        
        try:
            prompt = self._create_classification_prompt(text_content, keywords)
            response = self.model.generate_content(prompt)
            
            if response and response.text:
                return self._parse_classification_response(response.text)
            else:
                return self._fallback_classification(text_content, keywords)
                
        except Exception as e:
            logger.error(f"Error generating classification: {e}")
            return self._fallback_classification(text_content, keywords)
    
    def _create_executive_summary_prompt(self, analysis_data: Dict) -> str:
        """Create prompt for executive summary generation."""
        
        # Extract key information
        basic_stats = analysis_data.get('text_analysis', {}).get('basic_stats', {})
        keywords = analysis_data.get('text_analysis', {}).get('keywords', [])[:10]
        numerical_data = analysis_data.get('text_analysis', {}).get('numerical_data', {})
        document_type = analysis_data.get('document_type', 'Unknown')
        
        keyword_text = ", ".join([f"{word} ({count})" for word, count in keywords])
        
        prompt = f"""
You are a professional business analyst. Based on the following PDF document analysis, create a comprehensive executive summary:

Document Information:
- Type: {document_type}
- Word Count: {basic_stats.get('word_count', 0):,}
- Sentence Count: {basic_stats.get('sentence_count', 0)}
- Reading Level: Professional

Key Topics and Frequency:
{keyword_text}

Numerical Data Found:
- Total numbers: {len(numerical_data.get('all_numbers', []))}
- Percentages: {len(numerical_data.get('percentages', []))}
- Currency values: {len(numerical_data.get('currencies', []))}

Please provide:
1. A 2-3 sentence overview of the document
2. Key themes and topics identified
3. Notable numerical insights (if any)
4. Overall assessment of document importance and content quality

Keep the summary professional, concise, and actionable. Focus on business value and key takeaways.
"""
        return prompt
    
    def _create_insights_prompt(self, analysis_data: Dict) -> str:
        """Create prompt for insights generation."""
        
        keywords = analysis_data.get('text_analysis', {}).get('keywords', [])[:15]
        numerical_data = analysis_data.get('text_analysis', {}).get('numerical_data', {})
        
        prompt = f"""
As a data analyst, analyze this PDF document data and provide 5-7 key insights:

Top Keywords: {[word for word, count in keywords]}
Document has {len(numerical_data.get('all_numbers', []))} numerical values
Document type: {analysis_data.get('document_type', 'Unknown')}

Provide insights about:
1. Content themes and focus areas
2. Data richness and analytical value
3. Document complexity and target audience
4. Potential business applications
5. Notable patterns or trends

Format each insight as a bullet point starting with an emoji and category.
Example: "📊 Data Analysis: This document contains extensive quantitative data..."
"""
        return prompt
    
    def _create_recommendations_prompt(self, analysis_data: Dict) -> str:
        """Create prompt for recommendations generation."""
        
        document_type = analysis_data.get('document_type', 'Unknown')
        basic_stats = analysis_data.get('text_analysis', {}).get('basic_stats', {})
        
        prompt = f"""
Based on this {document_type} document analysis, provide 4-6 actionable recommendations:

Document Stats:
- {basic_stats.get('word_count', 0)} words
- Reading level: {analysis_data.get('readability', {}).get('reading_level', 'Unknown')}
- Contains numerical data: {'Yes' if analysis_data.get('text_analysis', {}).get('numerical_data', {}).get('all_numbers') else 'No'}

Provide recommendations for:
1. How to best utilize this document
2. What additional analysis might be valuable
3. Who should review this document
4. What actions should be taken based on the content

Format as numbered list. Be specific and actionable.
"""
        return prompt
    
    def _create_classification_prompt(self, text_content: str, keywords: List[str]) -> str:
        """Create prompt for document classification."""
        
        # Truncate text if too long
        text_sample = text_content[:2000] + "..." if len(text_content) > 2000 else text_content
        
        prompt = f"""
Analyze and classify this document. Provide your response in JSON format:

Document Sample:
{text_sample}

Top Keywords: {keywords[:10]}

Classify into one of these categories:
- Financial Report
- Research Paper  
- Business Plan
- Technical Documentation
- Marketing Material
- Legal Document
- Policy Document
- General Report
- Other

Respond with JSON:
{{
  "category": "category_name",
  "confidence": 0.85,
  "reasoning": "explanation of classification",
  "subcategory": "more specific type if applicable"
}}
"""
        return prompt
    
    def _parse_recommendations(self, response_text: str) -> List[str]:
        """Parse recommendations from LLM response."""
        lines = response_text.strip().split('\n')
        recommendations = []
        
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('•') or line.startswith('-')):
                # Clean up formatting
                clean_line = line.lstrip('0123456789.-• ').strip()
                if clean_line:
                    recommendations.append(clean_line)
        
        return recommendations[:6]  # Limit to 6 recommendations
    
    def _parse_classification_response(self, response_text: str) -> Dict:
        """Parse classification response from LLM."""
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                classification_data = json.loads(json_match.group())
                return classification_data
        except:
            pass
        
        # Fallback parsing
        return {
            "category": "General Report",
            "confidence": 0.5,
            "reasoning": "Unable to parse LLM classification response",
            "subcategory": "Unknown"
        }
    
    def _fallback_executive_summary(self, analysis_data: Dict) -> str:
        """Fallback executive summary when LLM is not available."""
        basic_stats = analysis_data.get('text_analysis', {}).get('basic_stats', {})
        keywords = analysis_data.get('text_analysis', {}).get('keywords', [])[:5]
        
        word_count = basic_stats.get('word_count', 0)
        top_keywords = [word for word, count in keywords]
        
        return f"""
This document contains {word_count:,} words and focuses primarily on {', '.join(top_keywords[:3]) if top_keywords else 'various topics'}. 

The analysis reveals a {analysis_data.get('document_type', 'general')} document with 
{len(analysis_data.get('text_analysis', {}).get('numerical_data', {}).get('all_numbers', []))} numerical data points. 

Key themes include {', '.join(top_keywords[:5]) if top_keywords else 'standard business topics'}, 
indicating this document may be valuable for stakeholders interested in these areas.

Note: Enhanced AI-generated summary requires Google API key configuration.
"""
    
    def _fallback_insights_report(self, analysis_data: Dict) -> str:
        """Fallback insights when LLM is not available."""
        return """
📄 Document Analysis: Standard text processing completed successfully.
📊 Data Content: Numerical values and key themes have been extracted.
🔍 Content Focus: Keywords indicate the main topics and areas of emphasis.
📈 Analytical Value: Document provides structured information for further analysis.
💡 Usage Recommendation: Consider reviewing extracted data and visualizations for insights.

Note: Enhanced AI-generated insights require Google API key configuration.
"""
    
    def _fallback_recommendations(self, analysis_data: Dict) -> List[str]:
        """Fallback recommendations when LLM is not available."""
        return [
            "Review the keyword analysis to understand main document themes",
            "Examine numerical data extractions for quantitative insights", 
            "Use generated visualizations to identify patterns and trends",
            "Consider the document classification for appropriate use cases",
            "Share relevant sections with stakeholders based on keyword relevance",
            "Configure Google API key for enhanced AI-powered recommendations"
        ]
    
    def _fallback_classification(self, text_content: str, keywords: List[str]) -> Dict:
        """Fallback classification when LLM is not available."""
        # Simple keyword-based classification
        business_keywords = ['revenue', 'profit', 'financial', 'business', 'quarterly']
        research_keywords = ['study', 'research', 'analysis', 'methodology', 'findings']
        
        business_score = sum(1 for keyword in keywords if keyword.lower() in business_keywords)
        research_score = sum(1 for keyword in keywords if keyword.lower() in research_keywords)
        
        if business_score > research_score:
            category = "Business Document"
        elif research_score > 0:
            category = "Research Document"
        else:
            category = "General Document"
        
        return {
            "category": category,
            "confidence": 0.6,
            "reasoning": "Basic keyword-based classification",
            "subcategory": "Standard Analysis"
        }


# Convenience function for easy usage
def create_llm_generator(api_key: Optional[str] = None) -> LLMReportGenerator:
    """Create and return an LLM report generator instance."""
    return LLMReportGenerator(api_key)


if __name__ == "__main__":
    # Test the LLM integration
    generator = create_llm_generator()
    
    if generator.is_available():
        print("✅ LLM integration is working!")
    else:
        print("⚠️ LLM integration requires Google API key")
        print("💡 Set GOOGLE_API_KEY environment variable or create .env file")
