"""
PDF Data Analysis Pipeline

This module orchestrates the complete analysis pipeline from PDF extraction to insights generation.
"""

import os
import sys
import logging
from typing import Dict, List, Optional
import json
from datetime import datetime

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_extractor import PDFExtractor
from data_processor import DataProcessor
from visualizer import DataVisualizer
from summarizer import TextSummarizer
from llm_generator import LLMReportGenerator

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PDFAnalyzer:
    """Main class for analyzing PDF documents."""
    
    def __init__(self, output_dir: str = "data/outputs"):
        """Initialize the PDF analyzer."""
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Initialize components
        self.processor = DataProcessor()
        self.visualizer = DataVisualizer(output_dir)
        self.summarizer = TextSummarizer()
        self.llm_generator = LLMReportGenerator()
        
        self.analysis_results = {}
    
    def analyze_pdf(self, pdf_path: str, generate_visualizations: bool = True) -> Dict:
        """Run complete analysis pipeline on a PDF file."""
        logger.info(f"Starting analysis of: {pdf_path}")
        
        try:
            # Step 1: Extract content from PDF
            logger.info("Step 1: Extracting PDF content...")
            extractor = PDFExtractor(pdf_path)
            extracted_data = extractor.extract_all()
            
            # Step 2: Process the extracted data
            logger.info("Step 2: Processing extracted data...")
            text_summary = self.processor.generate_text_summary(extracted_data['text'])
            processed_tables = self.processor.process_tables(extracted_data['tables'])
            document_type = self.processor.identify_document_type(
                extracted_data['text'], extracted_data['metadata']
            )
            
            # Step 3: Generate text summaries and insights
            logger.info("Step 3: Generating summaries and insights...")
            executive_summary = self.summarizer.generate_executive_summary(
                extracted_data['text'], extracted_data['metadata']
            )
            insights = self.summarizer.generate_insights(
                extracted_data['text'], text_summary['numerical_data']
            )
            
            # Step 3.5: Generate LLM-enhanced reports (if available)
            logger.info("Step 3.5: Generating LLM-enhanced reports...")
            llm_executive_summary = ""
            llm_insights = ""
            llm_recommendations = []
            llm_classification = {}
            
            if self.llm_generator.is_available():
                # Prepare data for LLM
                llm_data = {
                    'text_analysis': text_summary,
                    'document_type': document_type,
                    'readability': executive_summary.get('readability', {})
                }
                
                llm_executive_summary = self.llm_generator.generate_executive_summary(llm_data)
                llm_insights = self.llm_generator.generate_insights_report(llm_data)
                llm_recommendations = self.llm_generator.generate_recommendations(llm_data)
                llm_classification = self.llm_generator.generate_document_classification(
                    extracted_data['text'], [word for word, count in text_summary['keywords'][:10]]
                )
            else:
                logger.info("LLM not available - using standard analysis only")
            
            # Step 4: Create visualizations
            visualization_files = []
            if generate_visualizations:
                logger.info("Step 4: Creating visualizations...")
                
                # Get base filename for outputs
                base_name = os.path.splitext(os.path.basename(pdf_path))[0]
                
                # Word cloud
                if extracted_data['text']:
                    wordcloud_file = self.visualizer.create_word_cloud(
                        extracted_data['text'], 
                        f"Word Cloud - {base_name}",
                        f"{base_name}_wordcloud.png"
                    )
                    if wordcloud_file:
                        visualization_files.append(wordcloud_file)
                
                # Keywords chart
                if text_summary['keywords']:
                    keywords_file = self.visualizer.create_keyword_chart(
                        text_summary['keywords'],
                        f"Top Keywords - {base_name}",
                        f"{base_name}_keywords.png"
                    )
                    if keywords_file:
                        visualization_files.append(keywords_file)
                
                # Numerical distribution
                numbers = text_summary['numerical_data'].get('all_numbers', [])
                if numbers and len(numbers) > 1:
                    distribution_file = self.visualizer.create_numerical_distribution(
                        numbers,
                        f"Numerical Distribution - {base_name}",
                        f"{base_name}_distribution.png"
                    )
                    if distribution_file:
                        visualization_files.append(distribution_file)
                
                # Table visualizations
                for table_data in processed_tables:
                    if table_data.get('has_numeric_data'):
                        table_viz_file = self.visualizer.create_table_visualization(
                            table_data,
                            f"{base_name}_{table_data['name']}_analysis.png"
                        )
                        if table_viz_file:
                            visualization_files.append(table_viz_file)
                
                # Interactive dashboard
                dashboard_file = self.visualizer.create_interactive_dashboard(
                    text_summary,
                    f"{base_name}_dashboard.html"
                )
                if dashboard_file:
                    visualization_files.append(dashboard_file)
                
                # Comprehensive report
                report_file = self.visualizer.create_summary_report(
                    text_summary,
                    processed_tables,
                    f"{base_name}_report.png"
                )
                if report_file:
                    visualization_files.append(report_file)
            
            # Step 5: Compile results
            analysis_results = {
                'pdf_info': {
                    'file_path': pdf_path,
                    'file_name': os.path.basename(pdf_path),
                    'analysis_date': datetime.now().isoformat(),
                    'extraction_method': extracted_data['extraction_method']
                },
                'document_metadata': extracted_data['metadata'],
                'document_type': document_type,
                'text_analysis': text_summary,
                'executive_summary': executive_summary,
                'insights': insights,
                'tables': processed_tables,
                'visualizations': visualization_files,
                'llm_enhanced': {
                    'available': self.llm_generator.is_available(),
                    'executive_summary': llm_executive_summary,
                    'insights_report': llm_insights,
                    'recommendations': llm_recommendations,
                    'classification': llm_classification
                }
            }
            
            # Save analysis results
            results_file = os.path.join(self.output_dir, f"{base_name}_analysis_results.json")
            self.save_analysis_results(analysis_results, results_file)
            
            self.analysis_results = analysis_results
            logger.info("✅ Analysis complete!")
            
            return analysis_results
            
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            raise
    
    def save_analysis_results(self, results: Dict, file_path: str) -> None:
        """Save analysis results to JSON file."""
        try:
            # Convert numpy types to Python types for JSON serialization
            def convert_numpy(obj):
                if hasattr(obj, 'tolist'):
                    return obj.tolist()
                elif hasattr(obj, 'item'):
                    return obj.item()
                return obj
            
            # Clean results for JSON serialization
            cleaned_results = self._clean_for_json(results)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(cleaned_results, f, indent=2, ensure_ascii=False, default=convert_numpy)
            
            logger.info(f"Analysis results saved to: {file_path}")
            
        except Exception as e:
            logger.error(f"Error saving analysis results: {e}")
    
    def _clean_for_json(self, obj):
        """Recursively clean object for JSON serialization."""
        if isinstance(obj, dict):
            return {key: self._clean_for_json(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._clean_for_json(item) for item in obj]
        elif hasattr(obj, 'tolist'):  # numpy array
            return obj.tolist()
        elif hasattr(obj, 'item'):  # numpy scalar
            return obj.item()
        elif hasattr(obj, 'to_dict'):  # pandas DataFrame
            return obj.to_dict()
        elif str(type(obj)).startswith("<class 'pandas"):
            return str(obj)
        else:
            return obj
    
    def print_summary(self, results: Optional[Dict] = None) -> None:
        """Print a formatted summary of the analysis results."""
        if results is None:
            results = self.analysis_results
        
        if not results:
            print("❌ No analysis results available")
            return
        
        print("\n" + "="*80)
        print("📄 PDF ANALYSIS SUMMARY")
        print("="*80)
        
        # Basic info
        pdf_info = results['pdf_info']
        print(f"📁 File: {pdf_info['file_name']}")
        print(f"📅 Analyzed: {pdf_info['analysis_date'][:19]}")
        print(f"🔧 Method: {pdf_info['extraction_method']}")
        print(f"📋 Type: {results['document_type']}")
        
        # Document stats
        text_analysis = results['text_analysis']
        basic_stats = text_analysis['basic_stats']
        print(f"\n📊 DOCUMENT STATISTICS:")
        print(f"   Words: {basic_stats['word_count']:,}")
        print(f"   Sentences: {basic_stats['sentence_count']:,}")
        print(f"   Characters: {basic_stats['character_count']:,}")
        
        # Tables
        tables = results['tables']
        print(f"\n📋 TABLES FOUND: {len(tables)}")
        for i, table in enumerate(tables[:3]):  # Show first 3 tables
            print(f"   Table {i+1}: {table['shape'][0]}x{table['shape'][1]} "
                  f"({'numeric data' if table['has_numeric_data'] else 'text data'})")
        
        # Top keywords
        keywords = text_analysis['keywords'][:8]
        print(f"\n🔑 TOP KEYWORDS:")
        for word, count in keywords:
            print(f"   {word}: {count}")
        
        # Key insights
        insights = results['insights']
        print(f"\n💡 KEY INSIGHTS:")
        for insight in insights[:5]:
            print(f"   • {insight}")
        
        # Numerical data
        numerical_data = text_analysis['numerical_data']
        if numerical_data['all_numbers']:
            print(f"\n📈 NUMERICAL DATA:")
            print(f"   Numbers found: {len(numerical_data['all_numbers'])}")
            print(f"   Percentages: {len(numerical_data['percentages'])}")
            if numerical_data['statistics']:
                stats = numerical_data['statistics']
                print(f"   Range: {stats['min']:.2f} - {stats['max']:.2f}")
                print(f"   Mean: {stats['mean']:.2f}")
        
        # Visualizations
        visualizations = results['visualizations']
        print(f"\n🎨 VISUALIZATIONS CREATED: {len(visualizations)}")
        for viz_file in visualizations:
            filename = os.path.basename(viz_file)
            print(f"   📊 {filename}")
        
        # Executive summary
        exec_summary = results['executive_summary']
        print(f"\n📝 EXECUTIVE SUMMARY:")
        print(f"   Reading time: {exec_summary['document_info']['estimated_reading_time_minutes']} minutes")
        print(f"   Reading level: {exec_summary['readability'].get('reading_level', 'Unknown')}")
        print(f"\n   Key Points:")
        for i, point in enumerate(exec_summary['key_points'][:3], 1):
            print(f"   {i}. {point[:100]}{'...' if len(point) > 100 else ''}")
        
        print("\n" + "="*80)


def main():
    """Main function for command line usage."""
    if len(sys.argv) < 2:
        print("Usage: python analyzer.py <pdf_file_path> [--no-viz]")
        print("       python analyzer.py <pdf_file_path> --no-viz  # Skip visualizations")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    generate_viz = "--no-viz" not in sys.argv
    
    if not os.path.exists(pdf_path):
        print(f"❌ Error: PDF file not found: {pdf_path}")
        sys.exit(1)
    
    try:
        # Initialize analyzer
        analyzer = PDFAnalyzer()
        
        # Run analysis
        results = analyzer.analyze_pdf(pdf_path, generate_visualizations=generate_viz)
        
        # Print summary
        analyzer.print_summary(results)
        
        print(f"\n✅ Analysis complete! Results saved to: {analyzer.output_dir}")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
