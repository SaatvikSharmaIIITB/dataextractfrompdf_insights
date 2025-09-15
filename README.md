# 📄 PDF Data Analyzer with AI Intelligence

A powerful web application for analyzing PDF documents using advanced NLP techniques and Large Language Model (LLM) integration. Extract insights, generate summaries, and create visualizations from any PDF document.

## 🚀 Features

### � Core Analysis
- **Text Extraction**: Extract text and tables from PDF documents
- **Data Processing**: Advanced keyword analysis, numerical data extraction
- **Visualizations**: Word clouds, keyword charts, and interactive dashboards
- **Document Classification**: Automatic document type detection

### 🤖 AI-Enhanced Analysis (LLM Integration)
- **Intelligent Summaries**: AI-generated executive summaries using Google Gemini Pro
- **Business Insights**: Context-aware analysis and recommendations
- **Document Classification**: Advanced categorization with confidence scoring
- **Professional Reporting**: Industry-specific insights and actionable recommendations

### 🎯 Document Types Supported
- Financial Reports
- Research Papers
- Business Proposals
- Technical Documentation
- Policy Documents
- Marketing Materials
- And more...

## 🛠️ Technology Stack

- **Frontend**: Streamlit (Interactive Web UI)
- **Backend**: Python 3.13
- **PDF Processing**: PyPDF2, pdfplumber
- **NLP**: NLTK, scikit-learn, textstat
- **Visualizations**: matplotlib, seaborn, plotly, wordcloud
- **AI Integration**: Google Generative AI (Gemini Pro)
- **Data Analysis**: pandas, numpy

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- Google Generative AI API key (optional, for enhanced features)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd codingproject_2
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API key (optional)**
   ```bash
   cp .env.example .env
   # Edit .env and add your Google API key
   ```

5. **Download NLTK data**
   ```bash
   python -c "import nltk; nltk.download('punkt_tab'); nltk.download('stopwords'); nltk.download('vader_lexicon')"
   ```

## 🎯 Usage

### Web Application
```bash
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

### Command Line Demo
```bash
python demo_analysis.py
```

### Test with Sample PDFs
```bash
python create_sample_pdfs.py  # Generate sample PDFs
# Then upload them through the web interface
```

## 📁 Project Structure

```
codingproject_2/
├── src/                          # Core modules
│   ├── analyzer.py              # Main analysis orchestrator
│   ├── pdf_extractor.py         # PDF text extraction
│   ├── data_processor.py        # Text processing and NLP
│   ├── visualizer.py            # Data visualization
│   ├── summarizer.py            # Text summarization
│   └── llm_generator.py         # LLM integration
├── notebooks/                   # Jupyter notebooks
│   └── pdf_analysis_demo.ipynb # Tutorial notebook
├── sample_pdfs/                 # Sample PDF files
├── app.py                       # Streamlit web application
├── requirements.txt             # Python dependencies
├── .env.example                # Environment variables template
└── README.md                   # This file
```

## 🤖 LLM Integration

The application supports AI-enhanced analysis using Google's Gemini Pro model:

### Features
- **Executive Summaries**: Professional business-focused summaries
- **Insights Reports**: Deep analysis with context understanding
- **Recommendations**: Actionable next steps based on content
- **Classification**: Intelligent document categorization

### Setup
1. Get a Google Generative AI API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Add it to your `.env` file or enter it in the web interface
3. The app will automatically enable enhanced features

### Example Output
```
Standard Analysis: "Found word 'revenue' 15 times"
AI Analysis: "Revenue focus indicates strong commercial performance 
             and strategic emphasis on growth metrics, suggesting 
             a business in expansion phase with robust tracking."
```

## 📊 Sample Documents

The project includes sample PDFs for testing:
- **Financial Report**: Corporate Q4 performance analysis
- **Research Paper**: Academic paper on Large Language Models
- **Business Proposal**: Startup funding proposal
- **Technical Documentation**: API documentation

Generate samples with:
```bash
python create_sample_pdfs.py
```

## 🔧 Configuration

### Environment Variables
```bash
# Google Generative AI API Key (optional)
GOOGLE_API_KEY=your_api_key_here
```

### Streamlit Configuration
The app automatically configures Streamlit for optimal performance.

## 📈 Performance

- **Processing Speed**: Typical 5-10 seconds for standard PDFs
- **LLM Enhancement**: Additional 3-5 seconds for AI analysis
- **Memory Usage**: Optimized for documents up to 50MB
- **Concurrent Users**: Supports multiple simultaneous analyses

## 🧪 Testing

### Quick Test
```bash
python demonstrate_llm.py  # Shows LLM functionality
python test_api_key.py     # Tests API key validity
```

### Full Analysis Test
1. Run `streamlit run app.py`
2. Upload a PDF from `sample_pdfs/`
3. Add your API key for enhanced features
4. Analyze and review results

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google Generative AI for LLM capabilities
- Streamlit for the web framework
- NLTK for natural language processing
- ReportLab for PDF generation (samples)

## 📞 Support

For issues or questions:
1. Check the documentation
2. Review sample outputs
3. Test with provided sample PDFs
4. Create an issue in the repository

---

**Transform your PDFs into actionable insights with AI-powered analysis!** 🚀
