#!/usr/bin/env python3
"""
Test script to verify all components work before running the full Streamlit app
"""

import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test if all modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import pandas as pd
        import numpy as np
        import matplotlib.pyplot as plt
        print("✅ Data analysis libraries imported successfully")
    except ImportError as e:
        print(f"❌ Data analysis libraries import failed: {e}")
        return False
    
    try:
        import PyPDF2
        import pdfplumber
        print("✅ PDF processing libraries imported successfully")
    except ImportError as e:
        print(f"❌ PDF processing libraries import failed: {e}")
        return False
    
    try:
        import google.generativeai as genai
        print("✅ Google Generative AI imported successfully")
    except ImportError as e:
        print(f"⚠️ Google Generative AI import failed: {e}")
        print("   This is optional - LLM features will be disabled without API key")
    
    try:
        from src.pdf_extractor import PDFExtractor
        from src.data_processor import DataProcessor
        from src.visualizer import DataVisualizer
        from src.summarizer import TextSummarizer
        from src.llm_generator import LLMReportGenerator
        from src.analyzer import PDFAnalyzer
        print("✅ Custom modules imported successfully")
    except ImportError as e:
        print(f"❌ Custom modules import failed: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic functionality with sample data"""
    print("\n🔬 Testing basic functionality...")
    
    try:
        from src.data_processor import DataProcessor
        from src.summarizer import TextSummarizer
        from src.llm_generator import LLMReportGenerator
        
        # Test data processor
        processor = DataProcessor()
        sample_text = "This is a sample financial report with 15% growth and $1,000,000 revenue."
        summary = processor.generate_text_summary(sample_text)
        print(f"✅ Data processor working - found {len(summary['keywords'])} keywords")
        
        # Test summarizer
        summarizer = TextSummarizer()
        exec_summary = summarizer.generate_executive_summary(sample_text)
        print("✅ Text summarizer working")
        
        # Test LLM generator (without API key)
        llm_gen = LLMReportGenerator()
        print(f"✅ LLM generator initialized - Available: {llm_gen.is_available()}")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 PDF Analyzer Component Test")
    print("="*50)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed!")
        return False
    
    # Test functionality
    if not test_basic_functionality():
        print("\n❌ Functionality tests failed!")
        return False
    
    print("\n✅ All tests passed!")
    print("\n🎯 Ready to run:")
    print("   streamlit run app.py")
    print("\n💡 For enhanced AI features:")
    print("   1. Get a Google API key from https://ai.google.dev/")
    print("   2. Enter it in the Streamlit sidebar")
    print("   3. Enjoy AI-powered insights!")
    
    return True

if __name__ == "__main__":
    main()
