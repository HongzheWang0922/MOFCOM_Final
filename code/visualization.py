"""
Visualization Module
====================

This module provides functions for visualizing TF-IDF analysis results,
including comparison charts between different years.

Main Functions:
---------------
- plot_dumbbell_chart: Compare scores between two years
- plot_bar_chart: Show score changes as horizontal bars
- plot_heatmap: Show all topics and countries in a heatmap
- plot_grouped_bar: Side-by-side comparison bars
- generate_all_visualizations: Create all charts for a comparison

Usage:
------
    from visualization import compare_years_and_visualize
    
    # Run full comparison and generate all visualizations
    compare_years_and_visualize(
        file_2023="../data/tfidf_result/tfidf_2023.xlsx",
        file_2015="../data/tfidf_result/tfidf_2015.xlsx",
        output_dir="../data/tfidf_result/img/"
    )

Author: MOFCOM Research Team
Version: 1.0.0
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import os


# Configure matplotlib for better output
def setup_plot_style():
    """
    Configure matplotlib style settings for publication-quality figures.
    
    Sets up:
    - Chinese font support
    - High DPI for clarity
    - Clean whitegrid style
    """
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    plt.rcParams['figure.dpi'] = 100
    sns.set_style("whitegrid")


def load_and_process_data(
    file_new: str, 
    file_old: str
) -> Tuple[pd.DataFrame, pd.DataFrame, List[str]]:
    """
    Load and align TF-IDF data from two time periods.
    
    This function reads TF-IDF results from two Excel files, finds common
    documents, and returns aligned DataFrames for comparison.
    
    Parameters:
    -----------
    file_new : str
        Path to the newer year's TF-IDF results Excel file
        
    file_old : str
        Path to the older year's TF-IDF results Excel file
        
    Returns:
    --------
    Tuple[pd.DataFrame, pd.DataFrame, List[str]]
        - df_new: Filtered DataFrame for newer year
        - df_old: Filtered DataFrame for older year
        - common_docs: List of document names present in both years
        
    Example:
    --------
    >>> df_2023, df_2015, common = load_and_process_data(
    ...     "../data/tfidf_result/tfidf_2023.xlsx",
    ...     "../data/tfidf_result/tfidf_2015.xlsx"
    ... )
    >>> print(f"Common documents: {len(common)}")
    Common documents: 65
    
    Notes:
    ------
    - Assumes first column is document name
    - Strips whitespace from document names
    - Sorts results for consistent ordering
    """
    # Read data
    df_new = pd.read_excel(file_new)
    df_old = pd.read_excel(file_old)
    
    # Get document column name
    doc_col = df_new.columns[0]
    
    # Find common documents
    docs_new = set(df_new[doc_col].str.strip())
    docs_old = set(df_old[doc_col].str.strip())
    common_docs = sorted(docs_new.intersection(docs_old))
    
    print(f"[INFO] Documents in newer file: {len(docs_new)}")
    print(f"[INFO] Documents in older file: {len(docs_old)}")
    print(f"[INFO] Common documents: {len(common_docs)}")
    
    # Filter to common documents
    df_new_filtered = df_new[df_new[doc_col].str.strip().isin(common_docs)].copy()
    df_old_filtered = df_old[df_old[doc_col].str.strip().isin(common_docs)].copy()
    
    # Set index
    df_new_filtered[doc_col] = df_new_filtered[doc_col].str.strip()
    df_old_filtered[doc_col] = df_old_filtered[doc_col].str.strip()
    df_new_filtered.set_index(doc_col, inplace=True)
    df_old_filtered.set_index(doc_col, inplace=True)
    
    # Sort for consistency
    df_new_filtered = df_new_filtered.sort_index()
    df_old_filtered = df_old_filtered.sort_index()
    
    return df_new_filtered, df_old_filtered, common_docs


def calculate_changes(
    df_new: pd.DataFrame, 
    df_old: pd.DataFrame, 
    top_k: int = 10
) -> Tuple[Dict, pd.DataFrame, pd.DataFrame]:
    """
    Calculate score changes between two time periods for each topic.
    
    Parameters:
    -----------
    df_new : pd.DataFrame
        TF-IDF scores for newer year (indexed by document)
        
    df_old : pd.DataFrame
        TF-IDF scores for older year (indexed by document)
        
    top_k : int, optional (default=10)
        Number of top-changing documents to track per topic
        
    Returns:
    --------
    Tuple[Dict, pd.DataFrame, pd.DataFrame]
        - topic_changes: Dict with top changers for each topic
        - df_change: Raw score differences
        - df_change_pct: Percentage changes
        
    Example:
    --------
    >>> changes, df_diff, df_pct = calculate_changes(df_2023, df_2015, top_k=10)
    >>> print(changes['Infrastructure']['countries'][:3])
    ['Country_A', 'Country_B', 'Country_C']
    """
    # Calculate changes
    df_change = df_new - df_old
    df_change_pct = ((df_new - df_old) / (df_old + 1e-10)) * 100
    
    topic_changes = {}
    
    for topic in df_change.columns:
        changes = df_change[topic].copy()
        changes_abs = changes.abs().sort_values(ascending=False)
        top_countries = changes_abs.head(top_k).index.tolist()
        
        topic_changes[topic] = {
            'countries': top_countries,
            'change': [changes[c] for c in top_countries],
            'score_old': [df_old.loc[c, topic] for c in top_countries],
            'score_new': [df_new.loc[c, topic] for c in top_countries],
            'change_pct': [df_change_pct.loc[c, topic] for c in top_countries]
        }
    
    return topic_changes, df_change, df_change_pct


def plot_dumbbell_chart(
    topic_changes: Dict,
    topic_name: str,
    year_old: str = "2015",
    year_new: str = "2023",
    save_path: Optional[str] = None,
    show: bool = True
) -> None:
    """
    Create a dumbbell chart showing score changes between two years.
    
    A dumbbell chart shows paired data points connected by lines,
    making it easy to see the direction and magnitude of changes.
    
    Parameters:
    -----------
    topic_changes : Dict
        Output from calculate_changes() containing change data
        
    topic_name : str
        Name of the topic to visualize
        
    year_old : str, optional (default="2015")
        Label for the older year
        
    year_new : str, optional (default="2023")
        Label for the newer year
        
    save_path : str, optional
        If provided, save the figure to this path
        
    show : bool, optional (default=True)
        If True, display the figure
        
    Example:
    --------
    >>> plot_dumbbell_chart(
    ...     topic_changes,
    ...     "Infrastructure",
    ...     save_path="../output/infrastructure_dumbbell.png"
    ... )
    """
    setup_plot_style()
    
    data = topic_changes[topic_name]
    countries = data['countries']
    score_old = data['score_old']
    score_new = data['score_new']
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    for i, country in enumerate(countries):
        # Connecting line
        ax.plot([score_old[i], score_new[i]], [i, i], 
               color='gray', linewidth=2, alpha=0.6, zorder=1)
        
        # Old year point
        ax.scatter(score_old[i], i, s=150, color='#3498db', 
                  label=year_old if i == 0 else '', zorder=2, alpha=0.8)
        
        # New year point
        ax.scatter(score_new[i], i, s=150, color='#e74c3c', 
                  label=year_new if i == 0 else '', zorder=2, alpha=0.8)
        
        # Change annotation
        change = score_new[i] - score_old[i]
        mid_point = (score_old[i] + score_new[i]) / 2
        ax.text(mid_point, i + 0.15, f'{change:+.4f}', 
               ha='center', va='bottom', fontsize=9, color='black')
    
    ax.set_yticks(range(len(countries)))
    ax.set_yticklabels(countries)
    ax.set_xlabel('TF-IDF Score', fontsize=12)
    ax.set_title(f'{topic_name} - Top {len(countries)} Countries by Score Change', 
                fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper right', fontsize=11)
    ax.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[INFO] Saved: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def plot_bar_chart(
    topic_changes: Dict,
    topic_name: str,
    save_path: Optional[str] = None,
    show: bool = True
) -> None:
    """
    Create a horizontal bar chart showing score changes.
    
    Positive changes are shown in red, negative in blue.
    
    Parameters:
    -----------
    topic_changes : Dict
        Output from calculate_changes()
        
    topic_name : str
        Name of the topic to visualize
        
    save_path : str, optional
        If provided, save the figure to this path
        
    show : bool, optional (default=True)
        If True, display the figure
        
    Example:
    --------
    >>> plot_bar_chart(topic_changes, "Infrastructure")
    """
    setup_plot_style()
    from matplotlib.patches import Patch
    
    data = topic_changes[topic_name]
    countries = data['countries']
    changes = data['change']
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    colors = ['#e74c3c' if c > 0 else '#3498db' for c in changes]
    bars = ax.barh(countries, changes, color=colors, alpha=0.7)
    
    # Add value labels
    for bar, change in zip(bars, changes):
        ax.text(change, bar.get_y() + bar.get_height()/2, 
               f'{change:+.4f}', 
               ha='left' if change > 0 else 'right', 
               va='center', fontsize=10, fontweight='bold')
    
    ax.axvline(x=0, color='black', linewidth=1)
    ax.set_xlabel('Score Change (New - Old)', fontsize=12)
    ax.set_title(f'{topic_name} - Score Changes', 
                fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Legend
    legend_elements = [
        Patch(facecolor='#e74c3c', alpha=0.7, label='Increase'),
        Patch(facecolor='#3498db', alpha=0.7, label='Decrease')
    ]
    ax.legend(handles=legend_elements, loc='lower right', fontsize=11)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[INFO] Saved: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def plot_heatmap(
    topic_changes: Dict,
    save_path: Optional[str] = None,
    show: bool = True
) -> None:
    """
    Create a heatmap showing changes across all topics and countries.
    
    Parameters:
    -----------
    topic_changes : Dict
        Output from calculate_changes()
        
    save_path : str, optional
        If provided, save the figure to this path
        
    show : bool, optional (default=True)
        If True, display the figure
        
    Example:
    --------
    >>> plot_heatmap(topic_changes, save_path="../output/heatmap.png")
    """
    setup_plot_style()
    
    # Collect all countries and topics
    all_countries = set()
    for topic_data in topic_changes.values():
        all_countries.update(topic_data['countries'])
    
    all_countries = sorted(all_countries)
    topics = list(topic_changes.keys())
    
    # Build change matrix
    change_matrix = np.zeros((len(all_countries), len(topics)))
    
    for j, topic in enumerate(topics):
        for country in topic_changes[topic]['countries']:
            if country in all_countries:
                i = all_countries.index(country)
                idx = topic_changes[topic]['countries'].index(country)
                change_matrix[i, j] = topic_changes[topic]['change'][idx]
    
    # Create heatmap
    fig, ax = plt.subplots(figsize=(16, 12))
    
    im = ax.imshow(change_matrix, cmap='RdBu_r', aspect='auto', vmin=-0.1, vmax=0.1)
    
    ax.set_xticks(np.arange(len(topics)))
    ax.set_yticks(np.arange(len(all_countries)))
    ax.set_xticklabels(topics, rotation=45, ha='right', fontsize=9)
    ax.set_yticklabels(all_countries, fontsize=9)
    
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Score Change', fontsize=11)
    
    ax.set_title('TF-IDF Score Changes Across All Topics', 
                fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[INFO] Saved: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def plot_grouped_bar(
    topic_changes: Dict,
    topic_name: str,
    year_old: str = "2015",
    year_new: str = "2023",
    save_path: Optional[str] = None,
    show: bool = True
) -> None:
    """
    Create a grouped bar chart comparing scores between two years.
    
    Parameters:
    -----------
    topic_changes : Dict
        Output from calculate_changes()
        
    topic_name : str
        Name of the topic to visualize
        
    year_old : str, optional (default="2015")
        Label for the older year
        
    year_new : str, optional (default="2023")
        Label for the newer year
        
    save_path : str, optional
        If provided, save the figure to this path
        
    show : bool, optional (default=True)
        If True, display the figure
    """
    setup_plot_style()
    
    data = topic_changes[topic_name]
    countries = data['countries']
    score_old = data['score_old']
    score_new = data['score_new']
    
    x = np.arange(len(countries))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    bars1 = ax.bar(x - width/2, score_old, width, label=year_old, 
                   color='#3498db', alpha=0.8)
    bars2 = ax.bar(x + width/2, score_new, width, label=year_new, 
                   color='#e74c3c', alpha=0.8)
    
    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.4f}', ha='center', va='bottom', fontsize=8)
    
    ax.set_xlabel('Countries', fontsize=12)
    ax.set_ylabel('TF-IDF Score', fontsize=12)
    ax.set_title(f'{topic_name} - Score Comparison ({year_old} vs {year_new})', 
                fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(countries, rotation=45, ha='right')
    ax.legend(fontsize=11)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"[INFO] Saved: {save_path}")
    
    if show:
        plt.show()
    else:
        plt.close()


def create_summary_report(
    topic_changes: Dict, 
    output_file: str
) -> pd.DataFrame:
    """
    Generate an Excel report summarizing all changes.
    
    Parameters:
    -----------
    topic_changes : Dict
        Output from calculate_changes()
        
    output_file : str
        Path to save the Excel report
        
    Returns:
    --------
    pd.DataFrame
        Summary DataFrame with all change data
    """
    summary_data = []
    
    for topic, data in topic_changes.items():
        for i, country in enumerate(data['countries']):
            summary_data.append({
                'Topic': topic,
                'Country': country,
                'Score_Old': data['score_old'][i],
                'Score_New': data['score_new'][i],
                'Change': data['change'][i],
                'Change_Pct': data['change_pct'][i]
            })
    
    df_summary = pd.DataFrame(summary_data)
    df_summary = df_summary.sort_values(['Topic', 'Change'], ascending=[True, False])
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df_summary.to_excel(output_file, index=False)
    print(f"[INFO] Summary report saved to: {output_file}")
    
    return df_summary


def compare_years_and_visualize(
    file_new: str,
    file_old: str,
    output_dir: str,
    year_old: str = "2015",
    year_new: str = "2023",
    top_k: int = 10,
    show_plots: bool = False
) -> Dict:
    """
    Complete comparison and visualization pipeline.
    
    This is the main entry point for comparing two years of TF-IDF data
    and generating all visualization outputs.
    
    Parameters:
    -----------
    file_new : str
        Path to the newer year's TF-IDF Excel file
        
    file_old : str
        Path to the older year's TF-IDF Excel file
        
    output_dir : str
        Directory to save all output files
        
    year_old : str, optional (default="2015")
        Label for older year
        
    year_new : str, optional (default="2023")
        Label for newer year
        
    top_k : int, optional (default=10)
        Number of top changers to show per topic
        
    show_plots : bool, optional (default=False)
        If True, display plots interactively
        
    Returns:
    --------
    Dict
        The topic_changes dictionary with all computed changes
        
    Example:
    --------
    >>> changes = compare_years_and_visualize(
    ...     file_new="../data/tfidf_result/tfidf_2023.xlsx",
    ...     file_old="../data/tfidf_result/tfidf_2015.xlsx",
    ...     output_dir="../data/tfidf_result/img/"
    ... )
    
    Generated Files:
    ----------------
    - {output_dir}/dumbbell_{topic}.png for each topic
    - {output_dir}/heatmap_all_changes.png
    - {output_dir}/../change_summary.xlsx
    """
    print("=" * 60)
    print("TF-IDF Comparison and Visualization")
    print("=" * 60)
    
    # Load and process data
    print("\n[STEP 1] Loading data...")
    df_new, df_old, common_docs = load_and_process_data(file_new, file_old)
    
    # Calculate changes
    print("\n[STEP 2] Calculating changes...")
    topic_changes, df_change, df_change_pct = calculate_changes(df_new, df_old, top_k)
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate summary report
    print("\n[STEP 3] Generating summary report...")
    summary_path = os.path.join(os.path.dirname(output_dir.rstrip('/')), 'change_summary.xlsx')
    create_summary_report(topic_changes, summary_path)
    
    # Generate visualizations
    print("\n[STEP 4] Generating visualizations...")
    topics = list(topic_changes.keys())
    
    for topic in topics:
        # Dumbbell chart
        save_path = os.path.join(output_dir, f'dumbbell_{topic}.png')
        plot_dumbbell_chart(
            topic_changes, topic, 
            year_old=year_old, year_new=year_new,
            save_path=save_path, show=show_plots
        )
    
    # Heatmap
    heatmap_path = os.path.join(output_dir, 'heatmap_all_changes.png')
    plot_heatmap(topic_changes, save_path=heatmap_path, show=show_plots)
    
    print("\n" + "=" * 60)
    print("Visualization complete!")
    print(f"Output directory: {output_dir}")
    print("=" * 60)
    
    return topic_changes


if __name__ == "__main__":
    print("Visualization Module")
    print("=" * 50)
    print("\nMain function: compare_years_and_visualize()")
    print("\nExample usage:")
    print("""
    from visualization import compare_years_and_visualize
    
    compare_years_and_visualize(
        file_new="../data/tfidf_result/tfidf_merged_scores_2023.xlsx",
        file_old="../data/tfidf_result/tfidf_2015_scores.xlsx",
        output_dir="../data/tfidf_result/img/"
    )
    """)

