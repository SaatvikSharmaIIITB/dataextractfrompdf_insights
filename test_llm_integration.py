"""
Simple test to verify LLM integration in the app
"""

import os
import sys
sys.path.append('src')

# Test the analyzer with LLM
from analyzer import PDFAnalyzer

# Set the API key
os.environ['GOOGLE_API_KEY'] = "AIzaSyBpFdnVO9ahUHCBwvDJHmxkVFWriKDLifI"

print("🔍 Testing PDF Analyzer with LLM integration...")

# Initialize analyzer
analyzer = PDFAnalyzer()

print(f"📊 LLM Generator available: {analyzer.llm_generator.is_available()}")

if analyzer.llm_generator.is_available():
    print("✅ LLM is properly configured and ready to use!")
    
    # Test a simple LLM call
    test_data = {
        'text_analysis': {
            'word_count': 100,
            'sentence_count': 5,
            'keywords': [('AI', 10), ('technology', 8), ('innovation', 6)]
        },
        'document_type': 'research',
        'readability': {'score': 12.5}
    }
    
    print("\n🤖 Testing LLM executive summary generation...")
    summary = analyzer.llm_generator.generate_executive_summary(test_data)
    print(f"Summary length: {len(summary)} characters")
    print(f"Summary preview: {summary[:200]}...")
    
else:
    print("❌ LLM is not available. Check API key and configuration.")
    print(f"API Key set: {'Yes' if analyzer.llm_generator.api_key else 'No'}")
    print(f"Model initialized: {'Yes' if analyzer.llm_generator.model else 'No'}")
