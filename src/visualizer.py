"""
Data Visualization Module

This module creates various charts, graphs, and visualizations from extracted PDF data.
"""

import os
import logging
from typing import Dict, List, Tuple, Optional, Any
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from wordcloud import WordCloud
from collections import Counter

# Set up plotting style
plt.style.use('default')
sns.set_palette("husl")

logger = logging.getLogger(__name__)


class DataVisualizer:
    """Class for creating visualizations from extracted PDF data."""
    
    def __init__(self, output_dir: str = "data/outputs"):
        """Initialize the visualizer with output directory."""
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # Color schemes
        self.colors = {
            'primary': '#1f77b4',
            'secondary': '#ff7f0e',
            'success': '#2ca02c',
            'danger': '#d62728',
            'warning': '#ff7f0e',
            'info': '#17a2b8'
        }
    
    def create_word_cloud(self, text: str, title: str = "Word Cloud", 
                         filename: Optional[str] = None) -> str:
        """Create a word cloud from text data."""
        try:
            # Create word cloud
            wordcloud = WordCloud(
                width=800,
                height=400,
                background_color='white',
                max_words=100,
                colormap='viridis'
            ).generate(text)
            
            # Create plot
            fig, ax = plt.subplots(figsize=(12, 6))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis('off')
            ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
            
            # Save plot
            if filename is None:
                filename = f"{title.lower().replace(' ', '_')}_wordcloud.png"
            
            filepath = os.path.join(self.output_dir, filename)
            plt.tight_layout()
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Word cloud saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating word cloud: {e}")
            return ""
    
    def create_keyword_chart(self, keywords: List[Tuple[str, int]], 
                           title: str = "Top Keywords", 
                           filename: Optional[str] = None) -> str:
        """Create a bar chart of top keywords."""
        try:
            if not keywords:
                return ""
            
            # Prepare data
            words, counts = zip(*keywords[:15])  # Top 15 keywords
            
            # Create bar chart
            fig, ax = plt.subplots(figsize=(12, 8))
            bars = ax.barh(words, counts, color=self.colors['primary'])
            
            # Customize chart
            ax.set_xlabel('Frequency', fontsize=12)
            ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
            ax.grid(axis='x', alpha=0.3)
            
            # Add value labels on bars
            for bar, count in zip(bars, counts):
                ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2, 
                       str(count), va='center', fontsize=10)
            
            # Invert y-axis to show highest frequency at top
            ax.invert_yaxis()
            
            # Save plot
            if filename is None:
                filename = f"{title.lower().replace(' ', '_')}_chart.png"
            
            filepath = os.path.join(self.output_dir, filename)
            plt.tight_layout()
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Keyword chart saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating keyword chart: {e}")
            return ""
    
    def create_numerical_distribution(self, numbers: List[float], 
                                    title: str = "Numerical Data Distribution",
                                    filename: Optional[str] = None) -> str:
        """Create histogram and box plot of numerical data."""
        try:
            if not numbers or len(numbers) < 2:
                return ""
            
            # Create subplots
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
            
            # Histogram
            ax1.hist(numbers, bins=min(30, len(numbers)//2), 
                    color=self.colors['primary'], alpha=0.7, edgecolor='black')
            ax1.set_xlabel('Value')
            ax1.set_ylabel('Frequency')
            ax1.set_title(f'{title} - Histogram')
            ax1.grid(True, alpha=0.3)
            
            # Box plot
            ax2.boxplot(numbers, vert=False, patch_artist=True,
                       boxprops=dict(facecolor=self.colors['secondary'], alpha=0.7))
            ax2.set_xlabel('Value')
            ax2.set_title(f'{title} - Box Plot')
            ax2.grid(True, alpha=0.3)
            
            # Add statistics text
            stats_text = f"""
            Count: {len(numbers)}
            Mean: {np.mean(numbers):.2f}
            Median: {np.median(numbers):.2f}
            Std Dev: {np.std(numbers):.2f}
            Min: {min(numbers):.2f}
            Max: {max(numbers):.2f}
            """
            
            fig.text(0.02, 0.02, stats_text, fontsize=10, 
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
            
            # Save plot
            if filename is None:
                filename = f"{title.lower().replace(' ', '_')}_distribution.png"
            
            filepath = os.path.join(self.output_dir, filename)
            plt.tight_layout()
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Distribution chart saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating distribution chart: {e}")
            return ""
    
    def create_table_visualization(self, table_data: Dict, 
                                 filename: Optional[str] = None) -> str:
        """Create visualizations for table data."""
        try:
            table = table_data.get('cleaned_table')
            if table is None or table.empty:
                return ""
            
            numeric_cols = table_data.get('numeric_columns', [])
            if not numeric_cols:
                return ""
            
            # Create correlation heatmap if multiple numeric columns
            if len(numeric_cols) > 1:
                fig, axes = plt.subplots(2, 2, figsize=(15, 12))
                fig.suptitle(f"Table Analysis: {table_data.get('name', 'Unknown')}", 
                           fontsize=16, fontweight='bold')
                
                # Correlation heatmap
                corr_matrix = table[numeric_cols].corr()
                sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                           ax=axes[0, 0], square=True)
                axes[0, 0].set_title('Correlation Matrix')
                
                # Distribution of first numeric column
                axes[0, 1].hist(table[numeric_cols[0]].dropna(), 
                              bins=min(20, len(table)//5), 
                              color=self.colors['primary'], alpha=0.7)
                axes[0, 1].set_title(f'Distribution: {numeric_cols[0]}')
                axes[0, 1].set_xlabel(numeric_cols[0])
                axes[0, 1].set_ylabel('Frequency')
                
                # Box plots for all numeric columns
                table[numeric_cols].boxplot(ax=axes[1, 0])
                axes[1, 0].set_title('Box Plots')
                axes[1, 0].tick_params(axis='x', rotation=45)
                
                # Summary statistics table
                summary_stats = table[numeric_cols].describe()
                axes[1, 1].axis('tight')
                axes[1, 1].axis('off')
                table_plot = axes[1, 1].table(cellText=summary_stats.round(2).values,
                                             rowLabels=summary_stats.index,
                                             colLabels=summary_stats.columns,
                                             cellLoc='center',
                                             loc='center')
                table_plot.auto_set_font_size(False)
                table_plot.set_fontsize(9)
                axes[1, 1].set_title('Summary Statistics')
                
            else:
                # Single numeric column
                fig, axes = plt.subplots(1, 2, figsize=(12, 5))
                fig.suptitle(f"Table Analysis: {table_data.get('name', 'Unknown')}", 
                           fontsize=14, fontweight='bold')
                
                col = numeric_cols[0]
                data = table[col].dropna()
                
                # Histogram
                axes[0].hist(data, bins=min(20, len(data)//3), 
                           color=self.colors['primary'], alpha=0.7)
                axes[0].set_title(f'Distribution: {col}')
                axes[0].set_xlabel(col)
                axes[0].set_ylabel('Frequency')
                
                # Box plot
                axes[1].boxplot(data)
                axes[1].set_title(f'Box Plot: {col}')
                axes[1].set_ylabel(col)
            
            # Save plot
            if filename is None:
                table_name = table_data.get('name', 'table').lower().replace(' ', '_')
                filename = f"{table_name}_analysis.png"
            
            filepath = os.path.join(self.output_dir, filename)
            plt.tight_layout()
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            plt.close()
            
            logger.info(f"Table visualization saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating table visualization: {e}")
            return ""
    
    def create_interactive_dashboard(self, data_summary: Dict, 
                                   filename: Optional[str] = None) -> str:
        """Create an interactive Plotly dashboard."""
        try:
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Document Statistics', 'Top Keywords', 
                              'Numerical Data', 'Key Phrases'),
                specs=[[{"type": "bar"}, {"type": "bar"}],
                       [{"type": "scatter"}, {"type": "bar"}]]
            )
            
            # Document statistics
            basic_stats = data_summary.get('basic_stats', {})
            if basic_stats:
                stats_names = list(basic_stats.keys())
                stats_values = list(basic_stats.values())
                
                fig.add_trace(
                    go.Bar(x=stats_names, y=stats_values, name="Statistics",
                          marker_color=self.colors['primary']),
                    row=1, col=1
                )
            
            # Top keywords
            keywords = data_summary.get('keywords', [])[:10]
            if keywords:
                words, counts = zip(*keywords)
                fig.add_trace(
                    go.Bar(x=list(counts), y=list(words), orientation='h',
                          name="Keywords", marker_color=self.colors['secondary']),
                    row=1, col=2
                )
            
            # Numerical data
            numerical_data = data_summary.get('numerical_data', {})
            numbers = numerical_data.get('all_numbers', [])
            if numbers:
                fig.add_trace(
                    go.Scatter(x=list(range(len(numbers))), y=numbers,
                             mode='markers', name="Numbers",
                             marker=dict(color=self.colors['success'])),
                    row=2, col=1
                )
            
            # Key phrases
            key_phrases = data_summary.get('key_phrases', [])[:8]
            if key_phrases:
                phrases, scores = zip(*key_phrases)
                fig.add_trace(
                    go.Bar(x=list(scores), y=list(phrases), orientation='h',
                          name="Key Phrases", marker_color=self.colors['warning']),
                    row=2, col=2
                )
            
            # Update layout
            fig.update_layout(
                title_text="PDF Content Analysis Dashboard",
                title_x=0.5,
                height=800,
                showlegend=False
            )
            
            # Save interactive plot
            if filename is None:
                filename = "interactive_dashboard.html"
            
            filepath = os.path.join(self.output_dir, filename)
            fig.write_html(filepath)
            
            logger.info(f"Interactive dashboard saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating interactive dashboard: {e}")
            return ""
    
    def create_summary_report(self, data_summary: Dict, tables: List[Dict],
                            filename: Optional[str] = None) -> str:
        """Create a comprehensive visual report."""
        try:
            # Create a large figure with multiple subplots
            fig = plt.figure(figsize=(20, 24))
            
            # Title
            fig.suptitle('PDF Analysis Report', fontsize=24, fontweight='bold', y=0.98)
            
            # Basic statistics (top left)
            ax1 = plt.subplot(4, 3, 1)
            basic_stats = data_summary.get('basic_stats', {})
            if basic_stats:
                stats_df = pd.DataFrame(list(basic_stats.items()), 
                                      columns=['Metric', 'Value'])
                ax1.axis('tight')
                ax1.axis('off')
                table = ax1.table(cellText=stats_df.values,
                                colLabels=stats_df.columns,
                                cellLoc='center',
                                loc='center')
                table.auto_set_font_size(False)
                table.set_fontsize(10)
                ax1.set_title('Document Statistics', fontweight='bold', pad=20)
            
            # Top keywords (top middle)
            ax2 = plt.subplot(4, 3, 2)
            keywords = data_summary.get('keywords', [])[:10]
            if keywords:
                words, counts = zip(*keywords)
                ax2.barh(words, counts, color=self.colors['primary'])
                ax2.set_xlabel('Frequency')
                ax2.set_title('Top Keywords', fontweight='bold')
                ax2.invert_yaxis()
            
            # Document type info (top right)
            ax3 = plt.subplot(4, 3, 3)
            ax3.text(0.5, 0.7, 'Document Analysis', ha='center', va='center',
                    fontsize=14, fontweight='bold', transform=ax3.transAxes)
            
            # Add document info
            info_text = f"""
            Tables Found: {len(tables)}
            Has Numerical Data: {'Yes' if data_summary.get('numerical_data', {}).get('all_numbers') else 'No'}
            Key Phrases: {len(data_summary.get('key_phrases', []))}
            """
            ax3.text(0.5, 0.3, info_text, ha='center', va='center',
                    fontsize=10, transform=ax3.transAxes,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))
            ax3.axis('off')
            
            # Numerical data distribution (second row, spans 2 columns)
            numbers = data_summary.get('numerical_data', {}).get('all_numbers', [])
            if numbers and len(numbers) > 1:
                ax4 = plt.subplot(4, 3, (4, 5))
                ax4.hist(numbers, bins=min(30, len(numbers)//2), 
                        color=self.colors['secondary'], alpha=0.7, edgecolor='black')
                ax4.set_xlabel('Value')
                ax4.set_ylabel('Frequency')
                ax4.set_title('Numerical Data Distribution', fontweight='bold')
                ax4.grid(True, alpha=0.3)
            
            # Key phrases (second row, right)
            ax5 = plt.subplot(4, 3, 6)
            key_phrases = data_summary.get('key_phrases', [])[:8]
            if key_phrases:
                phrases, scores = zip(*key_phrases)
                # Truncate long phrases
                phrases = [p[:20] + '...' if len(p) > 20 else p for p in phrases]
                ax5.barh(phrases, scores, color=self.colors['success'])
                ax5.set_xlabel('TF-IDF Score')
                ax5.set_title('Key Phrases', fontweight='bold')
                ax5.invert_yaxis()
            
            # Table summaries (bottom section)
            if tables:
                for i, table_data in enumerate(tables[:6]):  # Max 6 tables
                    ax = plt.subplot(4, 3, 7 + i)
                    
                    # Create table summary
                    table_info = [
                        ['Shape', f"{table_data['shape'][0]}x{table_data['shape'][1]}"],
                        ['Columns', str(len(table_data['columns']))],
                        ['Numeric Cols', str(len(table_data.get('numeric_columns', [])))]
                    ]
                    
                    ax.axis('tight')
                    ax.axis('off')
                    table = ax.table(cellText=table_info,
                                   colLabels=['Property', 'Value'],
                                   cellLoc='center',
                                   loc='center')
                    table.auto_set_font_size(False)
                    table.set_fontsize(8)
                    ax.set_title(f"Table {i+1}", fontweight='bold', fontsize=10)
            
            # Save the comprehensive report
            if filename is None:
                filename = "comprehensive_report.png"
            
            filepath = os.path.join(self.output_dir, filename)
            plt.tight_layout()
            plt.savefig(filepath, dpi=300, bbox_inches='tight', facecolor='white')
            plt.close()
            
            logger.info(f"Summary report saved: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Error creating summary report: {e}")
            return ""


if __name__ == "__main__":
    # Example usage
    visualizer = DataVisualizer()
    
    # Sample data
    sample_keywords = [('revenue', 15), ('profit', 12), ('growth', 10), ('market', 8)]
    sample_numbers = np.random.normal(100, 20, 50).tolist()
    
    # Create sample visualizations
    visualizer.create_keyword_chart(sample_keywords, "Sample Keywords")
    visualizer.create_numerical_distribution(sample_numbers, "Sample Distribution")
    
    print("✅ Sample visualizations created!")
