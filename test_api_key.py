"""
Test script to verify Google Generative AI API key functionality
"""

import os
import sys
sys.path.append('src')

try:
    import google.generativeai as genai
    from llm_generator import LLMReportGenerator
    
    # Test API key from .env.example
    API_KEY = "AIzaSyBpFdnVO9ahUHCBwvDJHmxkVFWriKDLifI"
    
    print("🔑 Testing Google Generative AI API Key...")
    print(f"API Key (first 20 chars): {API_KEY[:20]}...")
    
    # Configure the API
    genai.configure(api_key=API_KEY)
    
    # Test basic model connection
    print("\n📡 Testing model connection...")
    model = genai.GenerativeModel('gemini-pro')
    
    # Test simple prompt
    test_prompt = "Hello! Please respond with 'API connection successful' if you receive this message."
    print(f"\n📝 Sending test prompt: {test_prompt}")
    
    response = model.generate_content(test_prompt)
    print(f"\n✅ Response received: {response.text}")
    
    # Test LLM Report Generator
    print("\n🤖 Testing LLM Report Generator...")
    llm_generator = LLMReportGenerator(API_KEY)
    
    test_text = "This is a sample document about artificial intelligence and machine learning technologies. These technologies are transforming various industries including healthcare, finance, and education."
    
    summary = llm_generator.generate_executive_summary(test_text)
    print(f"\n📊 Executive Summary Generated:")
    print(summary)
    
    insights = llm_generator.generate_insights(test_text)
    print(f"\n💡 Insights Generated:")
    print(insights)
    
    print("\n🎉 ALL TESTS PASSED! Your API key is working correctly.")
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\nPossible issues:")
    print("1. API key might be invalid or expired")
    print("2. Network connection issues")
    print("3. API quota exceeded")
    print("4. Google AI service temporarily unavailable")
