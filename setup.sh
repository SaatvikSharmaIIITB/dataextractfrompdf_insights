#!/bin/bash

# PDF Data Analyzer Setup Script
echo "🚀 Setting up PDF Data Analyzer..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Download NLTK data
echo "🔤 Downloading NLTK data..."
python -c "
import nltk
try:
    nltk.download('punkt')
    nltk.download('stopwords')
    print('✅ NLTK data downloaded successfully')
except Exception as e:
    print(f'⚠️ NLTK download error: {e}')
"

# Create sample directories
echo "📁 Creating directory structure..."
mkdir -p data/raw data/processed data/outputs

# Test installation
echo "🧪 Testing installation..."
python -c "
import pandas as pd
import matplotlib.pyplot as plt
import PyPDF2
import pdfplumber
import nltk
import streamlit as st
print('✅ All packages imported successfully!')
print(f'📊 Pandas version: {pd.__version__}')
print(f'🔤 NLTK version: {nltk.__version__}')
"

echo ""
echo "✅ Setup complete!"
echo ""
echo "🎯 Next steps:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Run the Streamlit app: streamlit run app.py"
echo "3. Or use the Jupyter notebook: jupyter notebook notebooks/pdf_analysis_demo.ipynb"
echo "4. Or analyze a PDF directly: python src/analyzer.py path/to/your/file.pdf"
echo ""
echo "📄 Place your PDF files in the data/raw/ directory"
echo "📊 Results will be saved in data/outputs/"
