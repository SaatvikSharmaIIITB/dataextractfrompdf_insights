"""
Generate sample PDF files for testing the PDF analysis application
"""

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
import os

def create_sample_pdfs():
    """Create various sample PDF files for testing"""
    
    # Create samples directory
    samples_dir = "sample_pdfs"
    os.makedirs(samples_dir, exist_ok=True)
    
    # 1. Financial Report PDF
    create_financial_report(os.path.join(samples_dir, "financial_report_2024.pdf"))
    
    # 2. Research Paper PDF
    create_research_paper(os.path.join(samples_dir, "ai_research_paper.pdf"))
    
    # 3. Business Proposal PDF
    create_business_proposal(os.path.join(samples_dir, "startup_proposal.pdf"))
    
    # 4. Technical Documentation PDF
    create_technical_doc(os.path.join(samples_dir, "api_documentation.pdf"))
    
    print("✅ Sample PDF files created successfully!")
    print(f"📁 Location: {samples_dir}/")
    print("📋 Files created:")
    print("  1. financial_report_2024.pdf - Financial analysis with charts and data")
    print("  2. ai_research_paper.pdf - Academic research paper")
    print("  3. startup_proposal.pdf - Business proposal document")
    print("  4. api_documentation.pdf - Technical documentation")

def create_financial_report(filename):
    """Create a financial report PDF"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("TechCorp Financial Report Q4 2024", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Executive Summary
    exec_summary = Paragraph("""
    <b>Executive Summary</b><br/><br/>
    TechCorp demonstrated strong financial performance in Q4 2024, with revenue increasing by 15% 
    year-over-year to $2.4 million. Net profit margins improved to 18.5%, reflecting our focus on 
    operational efficiency and strategic cost management. Key highlights include:
    <br/><br/>
    • Revenue growth of 15% compared to Q4 2023<br/>
    • EBITDA margin expansion to 22.3%<br/>
    • Customer acquisition cost reduced by 8%<br/>
    • Cash reserves increased to $1.2 million<br/>
    • R&D investment maintained at 12% of revenue
    """, styles['Normal'])
    story.append(exec_summary)
    story.append(Spacer(1, 20))
    
    # Financial Data Table
    financial_data = [
        ['Metric', 'Q4 2024', 'Q4 2023', 'Change'],
        ['Revenue', '$2,400,000', '$2,087,000', '+15.0%'],
        ['Gross Profit', '$1,680,000', '$1,417,000', '+18.5%'],
        ['Operating Expenses', '$1,236,000', '$1,148,000', '+7.7%'],
        ['Net Income', '$444,000', '$269,000', '+65.1%'],
        ['EBITDA', '$535,200', '$418,000', '+28.0%'],
        ['Cash Flow', '$621,000', '$445,000', '+39.6%']
    ]
    
    table = Table(financial_data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(Paragraph("<b>Financial Performance Summary</b>", styles['Heading2']))
    story.append(Spacer(1, 10))
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Key Insights
    insights = Paragraph("""
    <b>Key Performance Insights</b><br/><br/>
    The significant improvement in financial metrics demonstrates the effectiveness of our strategic 
    initiatives. Revenue growth was driven primarily by expansion in the enterprise segment, which 
    now represents 65% of total revenue. The improvement in profit margins reflects successful 
    automation of key processes and strategic vendor negotiations that reduced operational costs by 12%.
    <br/><br/>
    Looking forward, we project continued growth in Q1 2025, with revenue expected to reach $2.7 million, 
    supported by our expanding product portfolio and strong market demand.
    """, styles['Normal'])
    story.append(insights)
    
    doc.build(story)

def create_research_paper(filename):
    """Create a research paper PDF"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("Advances in Large Language Models: A Comprehensive Analysis of GPT-4 and Beyond", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Abstract
    abstract = Paragraph("""
    <b>Abstract</b><br/><br/>
    This paper presents a comprehensive analysis of recent advances in Large Language Models (LLMs), 
    with particular focus on GPT-4 and emerging architectures. We examine the evolution of transformer-based 
    models, their capabilities in natural language understanding and generation, and their applications 
    across various domains. Our research includes performance benchmarks, architectural innovations, 
    and ethical considerations surrounding LLM deployment. Key findings indicate significant improvements 
    in reasoning capabilities, with GPT-4 achieving 87% accuracy on complex reasoning tasks compared to 
    73% for its predecessor. However, challenges remain in areas of factual accuracy, bias mitigation, 
    and computational efficiency.
    """, styles['Normal'])
    story.append(abstract)
    story.append(Spacer(1, 20))
    
    # Introduction
    intro = Paragraph("""
    <b>1. Introduction</b><br/><br/>
    Large Language Models have emerged as one of the most significant breakthroughs in artificial 
    intelligence research over the past decade. The progression from early neural language models 
    to sophisticated transformer architectures has revolutionized natural language processing 
    capabilities. GPT-4, released in 2023, represents a substantial leap forward in model 
    performance, demonstrating remarkable abilities in text generation, code synthesis, and 
    complex reasoning tasks.
    <br/><br/>
    The impact of these models extends beyond academic research, influencing industries ranging 
    from software development to content creation, education, and healthcare. This comprehensive 
    analysis aims to provide insights into the current state of LLM technology and its future 
    trajectory.
    """, styles['Normal'])
    story.append(intro)
    story.append(Spacer(1, 15))
    
    # Methodology
    methodology = Paragraph("""
    <b>2. Methodology</b><br/><br/>
    Our analysis employed a multi-faceted approach to evaluate LLM performance:
    <br/><br/>
    • <b>Benchmark Testing:</b> Comprehensive evaluation across 15 standardized NLP benchmarks<br/>
    • <b>Human Evaluation:</b> Expert assessment of model outputs across 1,000 diverse prompts<br/>
    • <b>Computational Analysis:</b> Performance profiling and efficiency measurements<br/>
    • <b>Bias Assessment:</b> Systematic evaluation of potential biases in model responses<br/>
    • <b>Real-world Applications:</b> Case studies across multiple industry verticals
    """, styles['Normal'])
    story.append(methodology)
    story.append(Spacer(1, 15))
    
    # Results
    results = Paragraph("""
    <b>3. Results and Findings</b><br/><br/>
    Our comprehensive evaluation revealed several key insights:
    <br/><br/>
    <b>Performance Improvements:</b> GPT-4 demonstrated substantial improvements across all tested 
    benchmarks, with an average performance increase of 23% compared to GPT-3.5. Particularly 
    notable improvements were observed in mathematical reasoning (34% improvement) and code 
    generation tasks (41% improvement).
    <br/><br/>
    <b>Reasoning Capabilities:</b> The model showed enhanced ability to perform multi-step reasoning, 
    with success rates of 87% on complex logical problems compared to 73% for previous versions. 
    This improvement is attributed to better training methodologies and architectural refinements.
    <br/><br/>
    <b>Limitations:</b> Despite improvements, challenges persist in factual accuracy for specialized 
    domains, with error rates of 12% for technical content and 8% for current events. Bias 
    mitigation remains an ongoing concern, particularly in sensitive topics.
    """, styles['Normal'])
    story.append(results)
    
    doc.build(story)

def create_business_proposal(filename):
    """Create a business proposal PDF"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("EcoTech Solutions: Sustainable Technology Startup Proposal", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Executive Summary
    exec_summary = Paragraph("""
    <b>Executive Summary</b><br/><br/>
    EcoTech Solutions is a pioneering startup focused on developing sustainable technology solutions 
    for the renewable energy sector. Our innovative IoT-based energy management platform optimizes 
    energy consumption in commercial buildings, reducing costs by up to 30% while minimizing 
    environmental impact. We are seeking $2.5 million in Series A funding to accelerate product 
    development and market expansion.
    <br/><br/>
    <b>Key Highlights:</b><br/>
    • Proven technology with 30% energy savings<br/>
    • Target market size of $47 billion by 2027<br/>
    • Strong founding team with 40+ years combined experience<br/>
    • Pilot program success with 15 commercial partners<br/>
    • Projected ROI of 350% for investors over 5 years
    """, styles['Normal'])
    story.append(exec_summary)
    story.append(Spacer(1, 20))
    
    # Market Analysis
    market = Paragraph("""
    <b>Market Analysis</b><br/><br/>
    The global smart building market is experiencing unprecedented growth, projected to reach 
    $47 billion by 2027 with a CAGR of 25.1%. Key market drivers include:
    <br/><br/>
    • Increasing focus on energy efficiency and sustainability<br/>
    • Government regulations promoting green building standards<br/>
    • Rising energy costs driving demand for optimization solutions<br/>
    • Growing adoption of IoT and smart building technologies<br/>
    • Corporate sustainability initiatives and ESG requirements
    <br/><br/>
    Our addressable market represents approximately $8.5 billion, with competitors primarily 
    offering partial solutions rather than comprehensive energy management platforms.
    """, styles['Normal'])
    story.append(market)
    story.append(Spacer(1, 15))
    
    # Financial Projections Table
    financial_projections = [
        ['Year', 'Revenue', 'Expenses', 'Net Income', 'Customers'],
        ['2024', '$500K', '$1.2M', '-$700K', '25'],
        ['2025', '$2.1M', '$2.8M', '-$700K', '85'],
        ['2026', '$5.8M', '$4.2M', '$1.6M', '180'],
        ['2027', '$12.3M', '$7.1M', '$5.2M', '350'],
        ['2028', '$24.7M', '$12.8M', '$11.9M', '600']
    ]
    
    table = Table(financial_projections)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(Paragraph("<b>Financial Projections (5-Year)</b>", styles['Heading2']))
    story.append(Spacer(1, 10))
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Funding Request
    funding = Paragraph("""
    <b>Funding Request</b><br/><br/>
    We are seeking $2.5 million in Series A funding to accelerate growth and market penetration. 
    The funding will be allocated as follows:
    <br/><br/>
    • Product Development (40%): $1.0M for platform enhancement and new features<br/>
    • Sales & Marketing (30%): $750K for customer acquisition and market expansion<br/>
    • Operations (20%): $500K for team expansion and infrastructure<br/>
    • Working Capital (10%): $250K for operational cash flow management
    <br/><br/>
    This investment will enable us to achieve profitability by Year 3 and position EcoTech 
    Solutions as a market leader in sustainable energy management technology.
    """, styles['Normal'])
    story.append(funding)
    
    doc.build(story)

def create_technical_doc(filename):
    """Create technical documentation PDF"""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("CloudAPI v2.1 - RESTful API Documentation", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Introduction
    intro = Paragraph("""
    <b>Introduction</b><br/><br/>
    CloudAPI v2.1 is a comprehensive RESTful API service designed for cloud-based data management 
    and analytics. This documentation provides detailed information about endpoints, authentication, 
    request/response formats, and implementation examples. The API supports JSON and XML data formats 
    with OAuth 2.0 authentication and rate limiting for optimal performance and security.
    <br/><br/>
    <b>Base URL:</b> https://api.cloudservice.com/v2.1<br/>
    <b>Authentication:</b> OAuth 2.0 Bearer Token<br/>
    <b>Rate Limit:</b> 1000 requests per hour<br/>
    <b>Response Format:</b> JSON (default) or XML
    """, styles['Normal'])
    story.append(intro)
    story.append(Spacer(1, 20))
    
    # API Endpoints Table
    api_endpoints = [
        ['Endpoint', 'Method', 'Description', 'Rate Limit'],
        ['/users', 'GET', 'Retrieve user list', '100/hr'],
        ['/users/{id}', 'GET', 'Get user details', '200/hr'],
        ['/users', 'POST', 'Create new user', '50/hr'],
        ['/data/upload', 'POST', 'Upload data file', '20/hr'],
        ['/analytics/report', 'GET', 'Generate analytics report', '30/hr'],
        ['/auth/token', 'POST', 'Obtain access token', '10/hr']
    ]
    
    table = Table(api_endpoints)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(Paragraph("<b>API Endpoints Overview</b>", styles['Heading2']))
    story.append(Spacer(1, 10))
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Authentication
    auth = Paragraph("""
    <b>Authentication</b><br/><br/>
    CloudAPI uses OAuth 2.0 for secure authentication. To access protected endpoints, include 
    the access token in the Authorization header:
    <br/><br/>
    <b>Header Format:</b><br/>
    Authorization: Bearer YOUR_ACCESS_TOKEN
    <br/><br/>
    <b>Token Acquisition:</b><br/>
    POST /auth/token<br/>
    Content-Type: application/json<br/><br/>
    {<br/>
    &nbsp;&nbsp;"client_id": "your_client_id",<br/>
    &nbsp;&nbsp;"client_secret": "your_client_secret",<br/>
    &nbsp;&nbsp;"grant_type": "client_credentials"<br/>
    }
    """, styles['Normal'])
    story.append(auth)
    story.append(Spacer(1, 15))
    
    # Error Codes
    error_codes = Paragraph("""
    <b>Error Handling</b><br/><br/>
    The API returns standard HTTP status codes along with detailed error messages:
    <br/><br/>
    • <b>200 OK:</b> Request successful<br/>
    • <b>201 Created:</b> Resource created successfully<br/>
    • <b>400 Bad Request:</b> Invalid request parameters<br/>
    • <b>401 Unauthorized:</b> Authentication required or failed<br/>
    • <b>403 Forbidden:</b> Insufficient permissions<br/>
    • <b>404 Not Found:</b> Resource not found<br/>
    • <b>429 Too Many Requests:</b> Rate limit exceeded<br/>
    • <b>500 Internal Server Error:</b> Server error occurred
    <br/><br/>
    Error responses include a JSON object with error code, message, and debugging information 
    to help developers troubleshoot issues efficiently.
    """, styles['Normal'])
    story.append(error_codes)
    
    doc.build(story)

if __name__ == "__main__":
    create_sample_pdfs()
