#!/usr/bin/env python3
"""
Demo: MOFCOM TF-IDF Analysis
============================

This script demonstrates how to use the MOFCOM TF-IDF analysis modules
for custom analysis workflows.

Run this script to see example outputs:
    python demo_analysis.py

"""

import os
import sys

# Ensure we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from topic_keywords import (
    TOPIC_KEYWORDS_ECONOMIC, 
    TOPIC_KEYWORDS_INVESTMENT,
    get_all_keywords,
    print_keyword_summary
)
from document_extractor import read_txt_files, extract_sections_new_format
from tfidf_analysis import analyze_documents, save_results


def demo_keyword_summary():
    """Demonstrate keyword configuration."""
    print("\n" + "="*60)
    print("DEMO 1: Topic Keywords Summary")
    print("="*60)
    
    print_keyword_summary()


def demo_single_year_analysis():
    """Demonstrate analysis for a single year."""
    print("\n" + "="*60)
    print("DEMO 2: Single Year Analysis (2023)")
    print("="*60)
    
    data_path = "../data/2023/"
    
    # Check if data exists
    if not os.path.exists(data_path):
        print(f"[SKIP] Data path not found: {data_path}")
        return
    
    # Read files
    print("\nStep 1: Reading files...")
    files = read_txt_files(data_path)
    print(f"  Found {len(files)} text files")
    
    # Show sample filenames
    print("\n  Sample files:")
    for filename in list(files.keys())[:5]:
        print(f"    - {filename}")
    
    # Extract sections
    print("\nStep 2: Extracting sections...")
    investment_docs, economic_docs = extract_sections_new_format(data_path, verbose=False)
    print(f"  Investment Environment sections: {len(investment_docs)}")
    print(f"  Economic Overview sections: {len(economic_docs)}")
    
    # Run TF-IDF analysis
    print("\nStep 3: Running TF-IDF analysis...")
    
    if investment_docs:
        df = analyze_documents(
            investment_docs[:5],  # Just first 5 for demo
            TOPIC_KEYWORDS_INVESTMENT,
            verbose=False
        )
        print(f"\n  Investment Environment Results (first 5 docs):")
        print(df.to_string(index=False))


def demo_custom_keywords():
    """Demonstrate custom keyword analysis."""
    print("\n" + "="*60)
    print("DEMO 3: Custom Keyword Analysis")
    print("="*60)
    
    # Define custom keywords
    custom_keywords = {
        "Technology": ["技术", "科技", "创新", "研发", "人工智能"],
        "Environment": ["环境", "绿色", "污染", "碳排放", "清洁"],
        "Population": ["人口", "劳动力", "人才", "教育", "培训"]
    }
    
    print("\nCustom keywords defined:")
    for topic, keywords in custom_keywords.items():
        print(f"  {topic}: {', '.join(keywords)}")
    
    # Create sample document
    sample_doc = [
        ("sample.txt", 
         "该国技术发展迅速，科技创新能力强。环境保护政策完善，"
         "碳排放逐年降低。人口结构年轻，劳动力资源丰富，教育水平高。"
         "技术人才储备充足，人工智能领域发展迅速。")
    ]
    
    print("\nSample document content:")
    print(f"  {sample_doc[0][1][:50]}...")
    
    # Run analysis
    print("\nRunning analysis with custom keywords...")
    df = analyze_documents(sample_doc, custom_keywords, verbose=False)
    
    print("\nResults:")
    print(df.to_string(index=False))


def demo_comparison():
    """Demonstrate year-over-year comparison."""
    print("\n" + "="*60)
    print("DEMO 4: Year Comparison Concept")
    print("="*60)
    
    print("""
To compare two years:

    from visualization import compare_years_and_visualize
    
    compare_years_and_visualize(
        file_new="../data/tfidf_result/tfidf_2023_scores.xlsx",
        file_old="../data/tfidf_result/tfidf_2015_scores.xlsx",
        output_dir="../data/tfidf_result/img/",
        year_old="2015",
        year_new="2023"
    )

This generates:
- Dumbbell charts for each topic
- Horizontal bar charts showing changes
- Heatmap of all topics × countries
- Excel summary report
    """)


def main():
    """Run all demos."""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║   MOFCOM TF-IDF Analysis - Demo Script                           ║
╚══════════════════════════════════════════════════════════════════╝
    """)
    
    demo_keyword_summary()
    demo_single_year_analysis()
    demo_custom_keywords()
    demo_comparison()
    
    print("\n" + "="*60)
    print("Demo complete! See main.py for full pipeline execution.")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()

