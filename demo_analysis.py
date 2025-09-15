"""
Demo script to test PDF analysis with LLM integration
This script will analyze the financial report and generate LLM-enhanced insights
"""

import os
import sys
sys.path.append('src')

from analyzer import PDFAnalyzer
import json

def main():
    # Set up API key
    api_key = "AIzaSyBpFdnVO9ahUHCBwvDJHmxkVFWriKDLifI"
    os.environ['GOOGLE_API_KEY'] = api_key
    
    print("🔍 PDF Analysis Demo with LLM Integration")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = PDFAnalyzer()
    
    print(f"📊 LLM Available: {analyzer.llm_generator.is_available()}")
    
    if not analyzer.llm_generator.is_available():
        print("❌ LLM not available. Check your API key.")
        return
    
    print("✅ LLM is ready!")
    print("\n🔄 Analyzing financial report...")
    
    # Analyze the financial report
    pdf_path = "sample_pdfs/financial_report_2024.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ File not found: {pdf_path}")
        return
    
    # Run analysis
    try:
        results = analyzer.analyze_pdf(pdf_path, generate_visualizations=False)
        
        print("\n📋 ANALYSIS RESULTS")
        print("=" * 50)
        
        # Show basic metrics
        text_analysis = results['text_analysis']
        print(f"📄 Document Length: {text_analysis['word_count']} words")
        print(f"📊 Sentences: {text_analysis['sentence_count']}")
        print(f"📈 Readability Score: {text_analysis.get('readability_score', 'N/A')}")
        
        # Show top keywords
        print(f"\n🔑 Top Keywords:")
        for i, (keyword, count) in enumerate(text_analysis['keywords'][:5], 1):
            print(f"  {i}. {keyword} ({count} times)")
        
        # Show LLM-enhanced results
        llm_enhanced = results.get('llm_enhanced', {})
        
        if llm_enhanced.get('available'):
            print("\n🤖 AI-ENHANCED ANALYSIS")
            print("=" * 50)
            
            # Executive Summary
            if llm_enhanced.get('executive_summary'):
                print("\n📊 AI Executive Summary:")
                print("-" * 30)
                print(llm_enhanced['executive_summary'])
            
            # Insights Report
            if llm_enhanced.get('insights_report'):
                print("\n💡 AI Insights Report:")
                print("-" * 30)
                print(llm_enhanced['insights_report'])
            
            # Recommendations
            if llm_enhanced.get('recommendations'):
                print("\n🎯 AI Recommendations:")
                print("-" * 30)
                for i, rec in enumerate(llm_enhanced['recommendations'][:3], 1):
                    print(f"{i}. {rec}")
            
            # Document Classification
            if llm_enhanced.get('classification'):
                print("\n📂 Document Classification:")
                print("-" * 30)
                classification = llm_enhanced['classification']
                print(f"Type: {classification.get('document_type', 'Unknown')}")
                print(f"Industry: {classification.get('industry', 'Unknown')}")
                print(f"Complexity: {classification.get('complexity_level', 'Unknown')}")
        
        else:
            print("\n❌ LLM analysis not available")
        
        print("\n✅ Analysis complete!")
        print("\n💡 Try uploading this PDF to your Streamlit app to see the full interactive experience!")
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
