"""
Quick Start Example - PDF Data Analyzer

This script demonstrates how to quickly analyze a PDF file using our analyzer.
"""

import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

def quick_demo():
    """Run a quick demonstration of the PDF analyzer"""
    
    print("🚀 PDF Data Analyzer - Quick Demo")
    print("="*50)
    
    try:
        # Import our analyzer
        from src.analyzer import PDFAnalyzer
        
        # Create sample text for demo (since we might not have a PDF file)
        sample_text = """
        Annual Financial Report 2023
        
        Executive Summary:
        Our company achieved remarkable growth in 2023 with total revenue of $5.2 million,
        representing a 22% increase from the previous year. Net profit margin improved to 18.5%
        from 15.2% in 2022. We expanded our workforce by 35% and increased market share to 12.8%.
        
        Key Metrics:
        - Total Revenue: $5,200,000
        - Operating Expenses: $4,100,000
        - Net Profit: $962,000
        - Employee Count: 180
        - Customer Satisfaction: 92.5%
        - Market Share: 12.8%
        
        The technology division led growth with 45% increase in sales.
        International expansion contributed 28% of total revenue.
        Customer retention rate improved to 94.2%.
        
        Future Outlook:
        We project 15-20% growth for 2024 based on strong market demand and planned expansions.
        """
        
        # Initialize processor for demo
        from src.data_processor import DataProcessor
        from src.summarizer import TextSummarizer
        
        processor = DataProcessor()
        summarizer = TextSummarizer()
        
        print("📄 Processing sample financial report...")
        
        # Process the text
        summary = processor.generate_text_summary(sample_text)
        exec_summary = summarizer.generate_executive_summary(sample_text)
        insights = summarizer.generate_insights(sample_text, summary['numerical_data'])
        
        print(f"\n📊 ANALYSIS RESULTS:")
        print(f"Words: {summary['basic_stats']['word_count']}")
        print(f"Sentences: {summary['basic_stats']['sentence_count']}")
        print(f"Numbers found: {len(summary['numerical_data']['all_numbers'])}")
        
        print(f"\n🔑 TOP KEYWORDS:")
        for word, count in summary['keywords'][:5]:
            print(f"  • {word}: {count}")
        
        print(f"\n💡 KEY INSIGHTS:")
        for insight in insights[:3]:
            print(f"  • {insight}")
        
        print(f"\n📝 EXECUTIVE SUMMARY:")
        print(exec_summary['summaries']['short'])
        
        print(f"\n✅ Demo complete!")
        print(f"\n🎯 To analyze your own PDF files:")
        print(f"1. Place PDF files in data/raw/")
        print(f"2. Run: python src/analyzer.py data/raw/your-file.pdf")
        print(f"3. Or use the web app: streamlit run app.py")
        
    except ImportError as e:
        print(f"❌ Error importing modules: {e}")
        print("💡 Make sure to run setup first: ./setup.sh")
    except Exception as e:
        print(f"❌ Error running demo: {e}")


if __name__ == "__main__":
    quick_demo()
