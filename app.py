"""
Streamlit Web Application for PDF Analysis

This is an interactive web interface for analyzing PDF documents.
Run with: streamlit run app.py
"""

import streamlit as st
import os
import sys
import json
import tempfile
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    # Fallback for direct execution
    from analyzer import PDFAnalyzer
    from pdf_extractor import PDFExtractor
    from data_processor import DataProcessor
    from visualizer import DataVisualizer
    from summarizer import TextSummarizer
    from llm_generator import LLMReportGenerator
except ImportError:
    from src.analyzer import PDFAnalyzer
    from src.pdf_extractor import PDFExtractor
    from src.data_processor import DataProcessor
    from src.visualizer import DataVisualizer
    from src.summarizer import TextSummarizer
    from src.llm_generator import LLMReportGenerator
    from llm_generator import LLMReportGenerator

# Page configuration
st.set_page_config(
    page_title="PDF Data Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #ff7f0e;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .insight-box {
        background-color: #e8f4fd;
        padding: 1rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<div class="main-header">📄 PDF Data Analyzer</div>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    Upload a PDF file to extract text, analyze data, generate insights, and create visualizations.
    Perfect for analyzing reports, research papers, financial documents, and more!
    """)
    
    # Sidebar
    with st.sidebar:
        st.header("🔧 Configuration")
        
        # API Key configuration
        st.subheader("🤖 LLM Configuration")
        google_api_key = st.text_input(
            "Google API Key (Optional)",
            type="password",
            help="Enter your Google Generative AI API key for enhanced reports",
            placeholder="Enter API key for enhanced AI features"
        )
        
        if google_api_key:
            st.success("✅ Google API key provided - Enhanced features enabled!")
            # Set the API key for the session
            os.environ['GOOGLE_API_KEY'] = google_api_key
            
            # Test LLM availability
            try:
                from llm_generator import LLMReportGenerator
                test_llm = LLMReportGenerator(google_api_key)
                if test_llm.is_available():
                    st.success("🤖 LLM Connection: Ready for AI-enhanced analysis!")
                else:
                    st.warning("⚠️ LLM Connection: API key may be invalid")
            except Exception as e:
                st.error(f"❌ LLM Error: {str(e)}")
        else:
            st.info("💡 Add your Google API key for AI-enhanced reports and insights")
        
        # Upload file
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=['pdf'],
            help="Upload a PDF file to analyze"
        )
        
        # Analysis options
        st.subheader("📊 Analysis Options")
        generate_visualizations = st.checkbox("Generate Visualizations", value=True)
        show_raw_text = st.checkbox("Show Raw Text", value=False)
        show_tables = st.checkbox("Show Extracted Tables", value=True)
        
        # Advanced options
        with st.expander("🔬 Advanced Options"):
            summary_length = st.selectbox(
                "Summary Length",
                ["Short (3 sentences)", "Medium (5 sentences)", "Long (8 sentences)"],
                index=1
            )
            
            max_keywords = st.slider("Max Keywords to Show", 5, 25, 15)
            max_insights = st.slider("Max Insights to Show", 3, 10, 5)
    
    # Main content
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        try:
            # Initialize analyzer
            if 'analyzer' not in st.session_state:
                st.session_state.analyzer = PDFAnalyzer()
            
            # Show progress
            with st.spinner("🔄 Analyzing PDF... This may take a moment."):
                progress_bar = st.progress(0)
                
                # Check LLM availability for this analysis
                llm_status = st.session_state.analyzer.llm_generator.is_available()
                if llm_status:
                    st.info("🤖 AI-Enhanced analysis enabled - generating intelligent insights...")
                else:
                    st.info("📊 Standard analysis mode - add API key for AI features")
                
                # Run analysis
                progress_bar.progress(20)
                results = st.session_state.analyzer.analyze_pdf(
                    tmp_file_path, 
                    generate_visualizations=generate_visualizations
                )
                progress_bar.progress(100)
            
            st.success("✅ Analysis complete!")
            
            # Display results
            display_analysis_results(results, show_raw_text, show_tables, 
                                   summary_length, max_keywords, max_insights)
            
        except Exception as e:
            st.error(f"❌ Error analyzing PDF: {str(e)}")
            st.exception(e)
        
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
    
    else:
        # Show example/demo content
        show_demo_content()


def display_analysis_results(results, show_raw_text, show_tables, 
                           summary_length, max_keywords, max_insights):
    """Display the analysis results in the Streamlit interface."""
    
    # Overview metrics
    st.markdown('<div class="sub-header">📊 Document Overview</div>', 
                unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    basic_stats = results['text_analysis']['basic_stats']
    with col1:
        st.metric("📝 Word Count", f"{basic_stats['word_count']:,}")
    with col2:
        st.metric("📄 Sentences", f"{basic_stats['sentence_count']:,}")
    with col3:
        st.metric("📋 Tables Found", len(results['tables']))
    with col4:
        reading_time = results['executive_summary']['document_info']['estimated_reading_time_minutes']
        st.metric("⏱️ Reading Time", f"{reading_time} min")
    
    # Document information
    st.markdown('<div class="sub-header">📋 Document Information</div>', 
                unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**File Information:**")
        st.write(f"• **Filename:** {results['pdf_info']['file_name']}")
        st.write(f"• **Document Type:** {results['document_type']}")
        st.write(f"• **Extraction Method:** {results['pdf_info']['extraction_method']}")
        st.write(f"• **Analysis Date:** {results['pdf_info']['analysis_date'][:19]}")
    
    with col2:
        metadata = results['document_metadata']
        if metadata:
            st.write("**PDF Metadata:**")
            for key, value in metadata.items():
                if value:
                    st.write(f"• **{key.title()}:** {value}")
    
    # Executive Summary
    st.markdown('<div class="sub-header">📝 Executive Summary</div>', 
                unsafe_allow_html=True)
    
    exec_summary = results['executive_summary']
    
    # Check if LLM-enhanced summary is available
    llm_enhanced = results.get('llm_enhanced', {})
    if llm_enhanced.get('available') and llm_enhanced.get('executive_summary'):
        st.subheader("🤖 AI-Enhanced Executive Summary")
        st.write(llm_enhanced['executive_summary'])
        
        # Show standard summary in expander
        with st.expander("📋 Standard Analysis Summary"):
            # Choose summary length
            if "Short" in summary_length:
                summary_text = exec_summary['summaries']['short']
            elif "Long" in summary_length:
                summary_text = exec_summary['summaries']['long']
            else:
                summary_text = exec_summary['summaries']['medium']
            st.write(summary_text)
    else:
        # Show standard summary
        # Choose summary length
        if "Short" in summary_length:
            summary_text = exec_summary['summaries']['short']
        elif "Long" in summary_length:
            summary_text = exec_summary['summaries']['long']
        else:
            summary_text = exec_summary['summaries']['medium']
        
        st.write(summary_text)
        
        if not llm_enhanced.get('available'):
            st.info("💡 Add your Google API key in the sidebar for AI-enhanced summaries!")
    
    # Key points
    st.write("**Key Points:**")
    for i, point in enumerate(exec_summary['key_points'][:6], 1):
        st.write(f"{i}. {point}")
    
    # Readability analysis
    readability = exec_summary['readability']
    if 'reading_level' in readability:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📖 Reading Level", readability['reading_level'])
        with col2:
            if 'flesch_reading_ease' in readability:
                st.metric("📊 Flesch Score", f"{readability['flesch_reading_ease']:.1f}")
        with col3:
            if 'avg_sentence_length' in readability:
                st.metric("📏 Avg Sentence Length", f"{readability['avg_sentence_length']:.1f}")
    
    # Insights
    st.markdown('<div class="sub-header">💡 Key Insights</div>', 
                unsafe_allow_html=True)
    
    # Show LLM insights if available
    if llm_enhanced.get('available') and llm_enhanced.get('insights_report'):
        st.subheader("🤖 AI-Generated Insights Report")
        st.write(llm_enhanced['insights_report'])
        
        # Show standard insights in expander
        with st.expander("📊 Standard Analysis Insights"):
            insights = results['insights'][:max_insights]
            for insight in insights:
                st.markdown(f'<div class="insight-box">{insight}</div>', 
                           unsafe_allow_html=True)
    else:
        # Show standard insights
        insights = results['insights'][:max_insights]
        for insight in insights:
            st.markdown(f'<div class="insight-box">{insight}</div>', 
                       unsafe_allow_html=True)
    
    # Show AI recommendations if available
    if llm_enhanced.get('available') and llm_enhanced.get('recommendations'):
        st.subheader("🎯 AI-Generated Recommendations")
        recommendations = llm_enhanced['recommendations']
        for i, recommendation in enumerate(recommendations, 1):
            st.write(f"{i}. {recommendation}")
    
    # Show enhanced classification if available
    if llm_enhanced.get('available') and llm_enhanced.get('classification'):
        classification = llm_enhanced['classification']
        st.subheader("🔍 AI Document Classification")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Document Type", classification.get('category', 'Unknown'))
            st.metric("Confidence", f"{classification.get('confidence', 0)*100:.1f}%")
        with col2:
            st.write("**Classification Reasoning:**")
            st.write(classification.get('reasoning', 'No reasoning provided'))
            if classification.get('subcategory'):
                st.write(f"**Subcategory:** {classification['subcategory']}")
    
    # Keywords and phrases
    st.markdown('<div class="sub-header">🔑 Keywords & Key Phrases</div>', 
                unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Top Keywords:**")
        keywords = results['text_analysis']['keywords'][:max_keywords]
        if keywords:
            # Create keywords chart
            words, counts = zip(*keywords)
            fig = px.bar(
                x=counts, y=words, orientation='h',
                title="Keyword Frequency",
                labels={'x': 'Frequency', 'y': 'Keywords'}
            )
            fig.update_layout(height=400, yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.write("**Key Phrases (TF-IDF):**")
        key_phrases = results['text_analysis']['key_phrases'][:10]
        if key_phrases:
            phrases, scores = zip(*key_phrases)
            fig = px.bar(
                x=scores, y=phrases, orientation='h',
                title="Key Phrases by Importance",
                labels={'x': 'TF-IDF Score', 'y': 'Phrases'}
            )
            fig.update_layout(height=400, yaxis={'categoryorder': 'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
    
    # Numerical data analysis
    numerical_data = results['text_analysis']['numerical_data']
    if numerical_data['all_numbers']:
        st.markdown('<div class="sub-header">📈 Numerical Data Analysis</div>', 
                    unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            stats = numerical_data['statistics']
            st.write("**Statistical Summary:**")
            st.write(f"• **Count:** {stats['count']}")
            st.write(f"• **Mean:** {stats['mean']:.2f}")
            st.write(f"• **Median:** {stats['median']:.2f}")
            st.write(f"• **Std Dev:** {stats['std']:.2f}")
            st.write(f"• **Range:** {stats['min']:.2f} - {stats['max']:.2f}")
            
            if numerical_data['percentages']:
                st.write(f"• **Percentages found:** {len(numerical_data['percentages'])}")
                st.write("• **Sample percentages:** " + ", ".join(numerical_data['percentages'][:5]))
        
        with col2:
            # Distribution chart
            numbers = numerical_data['all_numbers']
            fig = px.histogram(
                x=numbers,
                title="Distribution of Numerical Values",
                labels={'x': 'Value', 'y': 'Frequency'},
                nbins=min(30, len(numbers)//2)
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Tables
    if show_tables and results['tables']:
        st.markdown('<div class="sub-header">📋 Extracted Tables</div>', 
                    unsafe_allow_html=True)
        
        for i, table_data in enumerate(results['tables']):
            with st.expander(f"Table {i+1}: {table_data['name']} ({table_data['shape'][0]}x{table_data['shape'][1]})"):
                
                # Table info
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Shape:** {table_data['shape'][0]} rows × {table_data['shape'][1]} columns")
                    st.write(f"**Has Numeric Data:** {'Yes' if table_data['has_numeric_data'] else 'No'}")
                
                with col2:
                    if table_data['numeric_columns']:
                        st.write(f"**Numeric Columns:** {', '.join(table_data['numeric_columns'])}")
                
                # Display table
                table = table_data['cleaned_table']
                st.dataframe(table, use_container_width=True)
                
                # Table visualization
                if table_data['has_numeric_data'] and len(table_data['numeric_columns']) > 0:
                    numeric_col = table_data['numeric_columns'][0]
                    if not table[numeric_col].isna().all():
                        fig = px.line(
                            y=table[numeric_col].dropna(),
                            title=f"Trend: {numeric_col}",
                            labels={'x': 'Index', 'y': numeric_col}
                        )
                        st.plotly_chart(fig, use_container_width=True)
    
    # Visualizations
    if results['visualizations']:
        st.markdown('<div class="sub-header">🎨 Generated Visualizations</div>', 
                    unsafe_allow_html=True)
        
        # Display images
        image_files = [f for f in results['visualizations'] if f.endswith('.png')]
        html_files = [f for f in results['visualizations'] if f.endswith('.html')]
        
        if image_files:
            cols = st.columns(2)
            for i, img_file in enumerate(image_files):
                with cols[i % 2]:
                    if os.path.exists(img_file):
                        try:
                            image = Image.open(img_file)
                            st.image(image, caption=os.path.basename(img_file), use_column_width=True)
                        except Exception as e:
                            st.error(f"Could not display {img_file}: {e}")
        
        # Links to HTML files
        if html_files:
            st.write("**Interactive Dashboards:**")
            for html_file in html_files:
                if os.path.exists(html_file):
                    st.write(f"📊 [{os.path.basename(html_file)}](file://{html_file})")
    
    # Raw text
    if show_raw_text:
        st.markdown('<div class="sub-header">📄 Raw Extracted Text</div>', 
                    unsafe_allow_html=True)
        
        text_content = results['text_analysis'].get('sentences', [])
        if text_content:
            # Show first few sentences
            with st.expander("View Raw Text (First 10 sentences)"):
                for i, sentence in enumerate(text_content[:10], 1):
                    st.write(f"{i}. {sentence}")
            
            # Download option
            full_text = "\n".join(text_content)
            st.download_button(
                label="📥 Download Full Text",
                data=full_text,
                file_name=f"{results['pdf_info']['file_name']}_extracted_text.txt",
                mime="text/plain"
            )
    
    # Download results
    st.markdown('<div class="sub-header">💾 Download Results</div>', 
                unsafe_allow_html=True)
    
    # Prepare download data
    download_data = {
        'analysis_summary': {
            'file_name': results['pdf_info']['file_name'],
            'analysis_date': results['pdf_info']['analysis_date'],
            'document_type': results['document_type'],
            'word_count': basic_stats['word_count'],
            'sentence_count': basic_stats['sentence_count'],
            'tables_count': len(results['tables'])
        },
        'executive_summary': exec_summary,
        'insights': insights,
        'keywords': keywords,
        'numerical_analysis': numerical_data
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.download_button(
            label="📊 Download Analysis (JSON)",
            data=json.dumps(download_data, indent=2),
            file_name=f"{results['pdf_info']['file_name']}_analysis.json",
            mime="application/json"
        )
    
    with col2:
        # Create summary report text
        summary_report = create_text_summary_report(results)
        st.download_button(
            label="📋 Download Summary Report (TXT)",
            data=summary_report,
            file_name=f"{results['pdf_info']['file_name']}_summary.txt",
            mime="text/plain"
        )


def create_text_summary_report(results):
    """Create a text-based summary report."""
    basic_stats = results['text_analysis']['basic_stats']
    exec_summary = results['executive_summary']
    
    report = f"""
PDF ANALYSIS SUMMARY REPORT
===========================

File Information:
- File Name: {results['pdf_info']['file_name']}
- Analysis Date: {results['pdf_info']['analysis_date'][:19]}
- Document Type: {results['document_type']}
- Extraction Method: {results['pdf_info']['extraction_method']}

Document Statistics:
- Word Count: {basic_stats['word_count']:,}
- Sentence Count: {basic_stats['sentence_count']:,}
- Character Count: {basic_stats['character_count']:,}
- Tables Found: {len(results['tables'])}
- Reading Time: {exec_summary['document_info']['estimated_reading_time_minutes']} minutes

Executive Summary:
{exec_summary['summaries']['medium']}

Key Points:
"""
    
    for i, point in enumerate(exec_summary['key_points'], 1):
        report += f"{i}. {point}\n"
    
    report += "\nKey Insights:\n"
    for insight in results['insights']:
        report += f"• {insight}\n"
    
    report += "\nTop Keywords:\n"
    for word, count in results['text_analysis']['keywords'][:10]:
        report += f"• {word}: {count}\n"
    
    if results['text_analysis']['numerical_data']['all_numbers']:
        stats = results['text_analysis']['numerical_data']['statistics']
        report += f"""
Numerical Data Summary:
- Numbers Found: {stats['count']}
- Mean Value: {stats['mean']:.2f}
- Range: {stats['min']:.2f} - {stats['max']:.2f}
- Standard Deviation: {stats['std']:.2f}
"""
    
    return report


def show_demo_content():
    """Show demo content when no file is uploaded."""
    st.markdown("""
    ## 🚀 Welcome to PDF Data Analyzer!
    
    This application helps you extract valuable insights from PDF documents. Here's what it can do:
    
    ### 📊 Features:
    - **Text Extraction**: Extract and clean text from PDF documents
    - **Data Analysis**: Identify keywords, key phrases, and numerical data
    - **Summarization**: Generate executive summaries and key points
    - **Visualizations**: Create charts, graphs, and word clouds
    - **Table Processing**: Extract and analyze tabular data
    - **Insights Generation**: Discover patterns and generate insights
    
    ### 📚 Supported Document Types:
    - **Financial Reports**: Quarterly reports, annual statements, financial analysis
    - **Research Papers**: Academic papers, scientific studies, white papers
    - **Business Reports**: Market analysis, survey results, business plans
    - **Technical Documents**: Manuals, specifications, technical guides
    - **General Documents**: Any text-based PDF document
    
    ### 🎯 Example Use Cases:
    1. **Financial Analysis**: Extract financial metrics and create trend visualizations
    2. **Research Review**: Summarize academic papers and identify key findings
    3. **Market Research**: Analyze market reports and extract key insights
    4. **Compliance Review**: Process regulatory documents and extract requirements
    5. **Content Analysis**: Analyze any document for key themes and topics
    
    ### 🔧 How to Use:
    1. Upload a PDF file using the sidebar
    2. Configure analysis options (visualizations, summary length, etc.)
    3. Wait for the analysis to complete
    4. Explore the results in the interactive interface
    5. Download the analysis results and visualizations
    
    **👆 Get started by uploading a PDF file in the sidebar!**
    """)
    
    # Sample visualizations
    st.subheader("📈 Sample Visualizations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Sample keyword chart
        sample_keywords = ['revenue', 'growth', 'market', 'strategy', 'analysis']
        sample_counts = [25, 20, 15, 12, 10]
        
        fig = px.bar(
            x=sample_counts, y=sample_keywords, orientation='h',
            title="Sample: Top Keywords",
            labels={'x': 'Frequency', 'y': 'Keywords'}
        )
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Sample distribution
        import numpy as np
        sample_data = np.random.normal(100, 25, 100)
        
        fig = px.histogram(
            x=sample_data,
            title="Sample: Numerical Distribution",
            labels={'x': 'Value', 'y': 'Frequency'},
            nbins=20
        )
        fig.update_layout(height=300)
        st.plotly_chart(fig, use_container_width=True)


if __name__ == "__main__":
    main()
