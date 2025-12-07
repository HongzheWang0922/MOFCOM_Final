#!/usr/bin/env python3
"""
MOFCOM TF-IDF Analysis - Main Execution Script
===============================================

This script provides a one-click solution to run the complete TF-IDF
analysis pipeline for MOFCOM country investment guide reports.

What this script does:
1. Extract sections from OCR text files (2015-2016 and 2022-2023)
2. Calculate TF-IDF scores for predefined topics
3. Generate comparison visualizations
4. Save all results to Excel files

Usage:
------
    # Run from the code directory
    cd MOFCOM_clean/code
    python main.py
    
    # Or run with options
    python main.py --years 2022 2023 --skip-viz

Requirements:
-------------
    pandas, numpy, matplotlib, seaborn, openpyxl

Author: MOFCOM Research Team
Version: 1.0.0
"""

import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from document_extractor import (
    extract_sections_new_format,
    extract_sections_old_format
)
from tfidf_analysis import analyze_documents, save_results
from topic_keywords import (
    TOPIC_KEYWORDS_ECONOMIC,
    TOPIC_KEYWORDS_INVESTMENT,
    get_all_keywords,
    print_keyword_summary
)
from visualization import compare_years_and_visualize


# =============================================================================
# CONFIGURATION
# =============================================================================

# Data paths (relative to code directory)
DATA_DIR = "../data"
OUTPUT_DIR = "../data/tfidf_result"

# Year configurations
YEAR_CONFIGS = {
    2022: {
        'data_path': f"{DATA_DIR}/2022/",
        'output_file': f"{OUTPUT_DIR}/tfidf_2022_scores.xlsx",
        'format': 'new'
    },
    2023: {
        'data_path': f"{DATA_DIR}/2023/",
        'output_file': f"{OUTPUT_DIR}/tfidf_2023_scores.xlsx",
        'format': 'new'
    },
    2016: {
        'data_path': f"{DATA_DIR}/2016_ocr/",
        'output_file': f"{OUTPUT_DIR}/tfidf_2016_scores.xlsx",
        'format': 'old',
        'target_regex': r'对外资的吸引力有多大',
        'next_regex': r'外国投资合作的法规和政策有哪些'
    },
    2015: {
        'data_path': f"{DATA_DIR}/2015_ocr/",
        'output_file': f"{OUTPUT_DIR}/tfidf_2015_scores.xlsx",
        'format': 'old',
        'target_regex': r'对外资的吸引力有多大',
        'next_regex': r'外国投资合作的法规和政策有哪些'
    }
}


# =============================================================================
# MAIN FUNCTIONS
# =============================================================================

def print_banner():
    """Print welcome banner."""
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   MOFCOM TF-IDF Analysis Pipeline                                ║
║   ────────────────────────────────                               ║
║   Ministry of Commerce Country Investment Guide Analysis         ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
    """)


def process_year_new_format(year: int, config: dict, verbose: bool = True) -> bool:
    """
    Process a year using the new format (2022+).
    
    Parameters:
    -----------
    year : int
        Year to process
    config : dict
        Configuration for this year
    verbose : bool
        Print progress messages
        
    Returns:
    --------
    bool
        True if successful, False otherwise
    """
    if verbose:
        print(f"\n{'='*60}")
        print(f"Processing Year {year} (New Format)")
        print(f"{'='*60}")
    
    try:
        # Extract sections
        if verbose:
            print(f"\n[1/3] Extracting sections from {config['data_path']}...")
        
        investment_docs, economic_docs = extract_sections_new_format(
            config['data_path'], 
            verbose=verbose
        )
        
        if not investment_docs and not economic_docs:
            print(f"[ERROR] No documents extracted for year {year}")
            return False
        
        # Combine documents and analyze
        if verbose:
            print(f"\n[2/3] Calculating TF-IDF scores...")
        
        # Analyze Investment Environment with investment keywords
        df_investment = analyze_documents(
            investment_docs, 
            TOPIC_KEYWORDS_INVESTMENT,
            verbose=verbose
        )
        
        # Analyze Economic Overview with economic keywords
        df_economic = analyze_documents(
            economic_docs,
            TOPIC_KEYWORDS_ECONOMIC,
            verbose=verbose
        )
        
        # Merge results (align by document name)
        if not df_investment.empty and not df_economic.empty:
            df_merged = df_investment.merge(
                df_economic, 
                on='Document', 
                how='outer'
            )
        elif not df_investment.empty:
            df_merged = df_investment
        else:
            df_merged = df_economic
        
        # Save results
        if verbose:
            print(f"\n[3/3] Saving results...")
        
        os.makedirs(os.path.dirname(config['output_file']), exist_ok=True)
        save_results(df_merged, config['output_file'], verbose=verbose)
        
        if verbose:
            print(f"\n[SUCCESS] Year {year} complete!")
            print(f"          Documents: {len(df_merged)}")
            print(f"          Topics: {len(df_merged.columns) - 1}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to process year {year}: {e}")
        import traceback
        traceback.print_exc()
        return False


def process_year_old_format(year: int, config: dict, verbose: bool = True) -> bool:
    """
    Process a year using the old format (2015-2016).
    
    Parameters:
    -----------
    year : int
        Year to process
    config : dict
        Configuration for this year
    verbose : bool
        Print progress messages
        
    Returns:
    --------
    bool
        True if successful, False otherwise
    """
    if verbose:
        print(f"\n{'='*60}")
        print(f"Processing Year {year} (Old Format)")
        print(f"{'='*60}")
    
    try:
        # Extract sections using regex
        if verbose:
            print(f"\n[1/2] Extracting sections from {config['data_path']}...")
        
        documents = extract_sections_old_format(
            config['data_path'],
            config['target_regex'],
            config['next_regex'],
            verbose=verbose
        )
        
        if not documents:
            print(f"[ERROR] No documents extracted for year {year}")
            return False
        
        # Analyze with all keywords
        if verbose:
            print(f"\n[2/2] Calculating TF-IDF scores...")
        
        df = analyze_documents(
            documents,
            get_all_keywords(),
            verbose=verbose
        )
        
        # Save results
        os.makedirs(os.path.dirname(config['output_file']), exist_ok=True)
        save_results(df, config['output_file'], verbose=verbose)
        
        if verbose:
            print(f"\n[SUCCESS] Year {year} complete!")
            print(f"          Documents: {len(df)}")
            print(f"          Topics: {len(df.columns) - 1}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Failed to process year {year}: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_visualization(verbose: bool = True) -> bool:
    """
    Run visualization comparing 2023 and 2015 data.
    
    Returns:
    --------
    bool
        True if successful, False otherwise
    """
    if verbose:
        print(f"\n{'='*60}")
        print("Generating Visualizations")
        print(f"{'='*60}")
    
    try:
        compare_years_and_visualize(
            file_new=f"{OUTPUT_DIR}/tfidf_2023_scores.xlsx",
            file_old=f"{OUTPUT_DIR}/tfidf_2015_scores.xlsx",
            output_dir=f"{OUTPUT_DIR}/img/",
            year_old="2015",
            year_new="2023",
            show_plots=False
        )
        return True
        
    except Exception as e:
        print(f"[ERROR] Visualization failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main entry point."""
    # Parse arguments
    parser = argparse.ArgumentParser(
        description='MOFCOM TF-IDF Analysis Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    # Run full pipeline
  python main.py --years 2022 2023  # Process specific years only
  python main.py --skip-viz         # Skip visualization step
  python main.py --show-keywords    # Just show keyword summary
        """
    )
    parser.add_argument(
        '--years', 
        nargs='+', 
        type=int,
        choices=[2015, 2016, 2022, 2023],
        help='Specific years to process (default: all)'
    )
    parser.add_argument(
        '--skip-viz',
        action='store_true',
        help='Skip visualization generation'
    )
    parser.add_argument(
        '--show-keywords',
        action='store_true',
        help='Show keyword summary and exit'
    )
    parser.add_argument(
        '--quiet',
        action='store_true',
        help='Reduce output verbosity'
    )
    
    args = parser.parse_args()
    verbose = not args.quiet
    
    # Print banner
    if verbose:
        print_banner()
    
    # Show keywords and exit if requested
    if args.show_keywords:
        print_keyword_summary()
        return 0
    
    # Determine which years to process
    years_to_process = args.years if args.years else [2015, 2016, 2022, 2023]
    
    if verbose:
        print(f"Years to process: {years_to_process}")
        print(f"Visualization: {'Disabled' if args.skip_viz else 'Enabled'}")
        print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Process each year
    results = {}
    for year in years_to_process:
        config = YEAR_CONFIGS.get(year)
        if not config:
            print(f"[WARNING] No configuration for year {year}, skipping")
            continue
        
        if config['format'] == 'new':
            results[year] = process_year_new_format(year, config, verbose)
        else:
            results[year] = process_year_old_format(year, config, verbose)
    
    # Generate visualizations
    if not args.skip_viz and 2015 in years_to_process and 2023 in years_to_process:
        if results.get(2015) and results.get(2023):
            run_visualization(verbose)
        else:
            print("[WARNING] Skipping visualization: 2015 or 2023 data not available")
    
    # Print summary
    if verbose:
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}")
        for year, success in results.items():
            status = "✓ Success" if success else "✗ Failed"
            print(f"  {year}: {status}")
        print(f"\nEnd time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Output directory: {os.path.abspath(OUTPUT_DIR)}")
    
    # Return exit code
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

