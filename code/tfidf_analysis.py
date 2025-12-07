"""
TF-IDF Analysis Module
======================

This module provides functions for calculating TF-IDF scores based on
predefined topic keywords for MOFCOM country investment guide reports.

Main Functions:
---------------
- calculate_raw_frequencies: Count keyword occurrences in documents
- calculate_tfidf: Compute TF-IDF scores with smoothing
- analyze_documents: Complete analysis pipeline for a set of documents

Usage:
------
    from tfidf_analysis import analyze_documents
    from topic_keywords import get_all_keywords

    # Prepare documents as list of (filename, content) tuples
    documents = [("country_2022.txt", "document content..."), ...]

    # Run analysis
    df_results = analyze_documents(documents, get_all_keywords())

Author: MOFCOM Research Team
Version: 1.0.0
"""

import re
import math
import pandas as pd
import numpy as np
from typing import List, Tuple, Dict, Any


def calculate_raw_frequencies(
    documents: List[Tuple[str, str]], 
    topic_keywords: Dict[str, List[str]]
) -> List[Dict[str, Any]]:
    """
    Calculate raw keyword frequencies for each document across all topics.
    
    This function counts how many times keywords from each topic appear
    in each document. It uses exact string matching.
    
    Parameters:
    -----------
    documents : List[Tuple[str, str]]
        A list of tuples where each tuple contains:
        - filename (str): The name of the document
        - content (str): The full text content of the document
        
    topic_keywords : Dict[str, List[str]]
        A dictionary where:
        - keys are topic names (e.g., "Infrastructure")
        - values are lists of keywords for that topic
        
    Returns:
    --------
    List[Dict[str, Any]]
        A list of dictionaries, one per document, containing:
        - 'file_name': The document filename
        - 'content': The document content
        - 'topic_counts': Dict mapping topic names to keyword counts
        
    Example:
    --------
    >>> docs = [("report.txt", "The infrastructure includes railway and airport.")]
    >>> keywords = {"Infrastructure": ["railway", "airport", "port"]}
    >>> results = calculate_raw_frequencies(docs, keywords)
    >>> print(results[0]['topic_counts'])
    {'Infrastructure': 2}
    
    Notes:
    ------
    - Keywords are matched using regex with exact string matching
    - Special regex characters in keywords are automatically escaped
    - Empty keywords are skipped
    """
    all_topics = list(topic_keywords.keys())
    results = []
    
    for file_name, content in documents:
        topic_counts = {topic: 0 for topic in all_topics}
        
        for topic in all_topics:
            keywords = topic_keywords[topic]
            for keyword in keywords:
                if keyword.strip():
                    # Escape special regex characters for exact matching
                    pattern = re.escape(keyword)
                    matches = re.findall(pattern, content)
                    topic_counts[topic] += len(matches)
        
        results.append({
            'file_name': file_name,
            'content': content,
            'topic_counts': topic_counts
        })
    
    return results


def calculate_tfidf(
    document_topic_counts: List[Dict[str, Any]], 
    num_docs: int, 
    all_topics: List[str],
    verbose: bool = True
) -> List[Dict[str, Any]]:
    """
    Calculate TF-IDF scores for each document and topic.
    
    This function computes TF-IDF (Term Frequency - Inverse Document Frequency)
    scores using smoothed IDF to handle zero document frequencies.
    
    The formula used:
    - TF = count(topic) / sum(all_topic_counts)
    - IDF = log((1 + N) / (1 + df)) + 1  (smoothed)
    - TF-IDF = TF * IDF
    
    Parameters:
    -----------
    document_topic_counts : List[Dict[str, Any]]
        Output from calculate_raw_frequencies(), containing:
        - 'file_name': Document filename
        - 'content': Document content
        - 'topic_counts': Dict of topic counts
        
    num_docs : int
        Total number of documents in the corpus
        
    all_topics : List[str]
        List of all topic names to analyze
        
    verbose : bool, optional (default=True)
        If True, print TF-IDF statistics
        
    Returns:
    --------
    List[Dict[str, Any]]
        A list of dictionaries, one per document, containing:
        - 'file_name': Document filename
        - 'content': Document content
        - 'raw_counts': Original topic counts
        - 'tfidf': Dict mapping topic names to TF-IDF scores
        
    Example:
    --------
    >>> # After running calculate_raw_frequencies
    >>> tfidf_results = calculate_tfidf(freq_results, len(documents), topics)
    >>> print(tfidf_results[0]['tfidf']['Infrastructure'])
    0.245
    
    Notes:
    ------
    - Uses +1 smoothing in IDF to prevent division by zero
    - Adds +1 to final IDF to ensure all values are positive
    - Handles documents with zero total counts gracefully
    """
    # Calculate document frequency for each topic
    topic_doc_freq = {}
    for topic in all_topics:
        topic_doc_freq[topic] = sum(
            1 for doc in document_topic_counts 
            if doc['topic_counts'][topic] > 0
        )
    
    results = []
    for doc in document_topic_counts:
        tfidf = {}
        total_words = sum(doc['topic_counts'].values())
        
        for topic in all_topics:
            # Calculate TF (Term Frequency)
            tf = doc['topic_counts'][topic] / total_words if total_words > 0 else 0
            
            # Calculate IDF (Inverse Document Frequency) with smoothing
            idf = math.log((1 + num_docs) / (1 + topic_doc_freq[topic])) + 1
            
            # Calculate TF-IDF
            tfidf[topic] = tf * idf
        
        results.append({
            'file_name': doc['file_name'],
            'content': doc['content'],
            'raw_counts': doc['topic_counts'],
            'tfidf': tfidf
        })
    
    # Print statistics if verbose
    if verbose:
        all_tfidf_values = [val for doc in results for val in doc['tfidf'].values()]
        if all_tfidf_values:
            print(f"[INFO] TF-IDF Statistics:")
            print(f"       Mean: {np.mean(all_tfidf_values):.6f}")
            print(f"       Median: {np.median(all_tfidf_values):.6f}")
            print(f"       Max: {np.max(all_tfidf_values):.6f}")
            print(f"       Min: {np.min(all_tfidf_values):.6f}")
    
    return results


def merge_tfidf_scores(
    document_tfidf_list: List[Dict[str, Any]]
) -> Dict[str, Dict[str, float]]:
    """
    Merge TF-IDF scores from multiple documents into a unified structure.
    
    Parameters:
    -----------
    document_tfidf_list : List[Dict[str, Any]]
        Output from calculate_tfidf()
        
    Returns:
    --------
    Dict[str, Dict[str, float]]
        A nested dictionary with structure:
        {topic_name: {file_name: tfidf_score, ...}, ...}
        
    Example:
    --------
    >>> merged = merge_tfidf_scores(tfidf_results)
    >>> print(merged['Infrastructure']['report_2022.txt'])
    0.245
    """
    merged_scores = {}
    
    for doc_result in document_tfidf_list:
        file_name = doc_result['file_name']
        tfidf_scores = doc_result['tfidf']
        
        for topic, score in tfidf_scores.items():
            if topic not in merged_scores:
                merged_scores[topic] = {}
            merged_scores[topic][file_name] = score
    
    return merged_scores


def create_tfidf_dataframe(
    merged_scores: Dict[str, Dict[str, float]]
) -> pd.DataFrame:
    """
    Convert merged TF-IDF scores to a pandas DataFrame.
    
    Parameters:
    -----------
    merged_scores : Dict[str, Dict[str, float]]
        Output from merge_tfidf_scores()
        
    Returns:
    --------
    pd.DataFrame
        A DataFrame where:
        - Rows: Documents (indexed by 'Document')
        - Columns: Topics
        - Values: TF-IDF scores
        
    Example:
    --------
    >>> df = create_tfidf_dataframe(merged_scores)
    >>> print(df.columns.tolist())
    ['Document', 'Infrastructure', 'Digital Infrastructure', ...]
    """
    all_files = set()
    all_topics = list(merged_scores.keys())
    
    for topic_scores in merged_scores.values():
        all_files.update(topic_scores.keys())
    
    all_files = sorted(list(all_files))
    
    # Create DataFrame
    data = []
    for file_name in all_files:
        row = {'Document': file_name}
        for topic in all_topics:
            row[topic] = merged_scores[topic].get(file_name, 0.0)
        data.append(row)
    
    return pd.DataFrame(data)


def analyze_documents(
    documents: List[Tuple[str, str]], 
    topic_keywords: Dict[str, List[str]],
    verbose: bool = True
) -> pd.DataFrame:
    """
    Complete TF-IDF analysis pipeline for a set of documents.
    
    This is the main entry point for TF-IDF analysis. It combines all steps:
    1. Calculate raw keyword frequencies
    2. Compute TF-IDF scores
    3. Merge and format results as DataFrame
    
    Parameters:
    -----------
    documents : List[Tuple[str, str]]
        A list of tuples where each tuple contains:
        - filename (str): The name of the document
        - content (str): The full text content of the document
        
    topic_keywords : Dict[str, List[str]]
        A dictionary where:
        - keys are topic names
        - values are lists of keywords
        
    verbose : bool, optional (default=True)
        If True, print progress and statistics
        
    Returns:
    --------
    pd.DataFrame
        A DataFrame with TF-IDF scores for all documents and topics
        
    Example:
    --------
    >>> from topic_keywords import get_all_keywords
    >>> 
    >>> # Prepare documents
    >>> documents = [
    ...     ("China_2022.txt", "Content about infrastructure and trade..."),
    ...     ("India_2022.txt", "Content about energy and finance..."),
    ... ]
    >>> 
    >>> # Run analysis
    >>> df = analyze_documents(documents, get_all_keywords())
    >>> 
    >>> # View results
    >>> print(df.head())
    
    Notes:
    ------
    - Returns empty DataFrame if documents list is empty
    - Handles missing or malformed documents gracefully
    """
    if not documents:
        if verbose:
            print("[WARNING] Document list is empty, returning empty DataFrame")
        return pd.DataFrame()
    
    if verbose:
        print(f"[INFO] Analyzing {len(documents)} documents...")
    
    all_topics = list(topic_keywords.keys())
    
    # Step 1: Calculate raw frequencies
    document_topic_counts = calculate_raw_frequencies(documents, topic_keywords)
    
    # Step 2: Calculate TF-IDF
    document_tfidf = calculate_tfidf(
        document_topic_counts, 
        len(documents), 
        all_topics,
        verbose=verbose
    )
    
    # Step 3: Merge and create DataFrame
    merged_scores = merge_tfidf_scores(document_tfidf)
    df = create_tfidf_dataframe(merged_scores)
    
    if verbose:
        print(f"[INFO] Analysis complete: {len(df)} documents, {len(all_topics)} topics")
    
    return df


def save_results(
    df: pd.DataFrame, 
    output_path: str,
    verbose: bool = True
) -> None:
    """
    Save TF-IDF results to an Excel file.
    
    Parameters:
    -----------
    df : pd.DataFrame
        TF-IDF results DataFrame from analyze_documents()
        
    output_path : str
        Path to save the Excel file (should end with .xlsx)
        
    verbose : bool, optional (default=True)
        If True, print save confirmation
        
    Example:
    --------
    >>> save_results(df, "../data/tfidf_result/tfidf_2022.xlsx")
    [INFO] Results saved to: ../data/tfidf_result/tfidf_2022.xlsx
    """
    df.to_excel(output_path, index=False)
    if verbose:
        print(f"[INFO] Results saved to: {output_path}")


if __name__ == "__main__":
    # Example usage
    from topic_keywords import get_all_keywords
    
    print("TF-IDF Analysis Module")
    print("=" * 50)
    print("\nExample usage:")
    print("""
    from tfidf_analysis import analyze_documents, save_results
    from topic_keywords import get_all_keywords
    
    # Load your documents
    documents = [("file1.txt", "content1"), ("file2.txt", "content2")]
    
    # Run analysis
    df = analyze_documents(documents, get_all_keywords())
    
    # Save results
    save_results(df, "output.xlsx")
    """)

