"""
Document Extraction Module
==========================

This module provides functions for extracting specific sections from
MOFCOM country investment guide reports based on table of contents
structure and regex patterns.

Main Functions:
---------------
- read_txt_files: Read all text files from a directory
- extract_table_of_contents: Parse TOC from a document
- extract_section_by_title: Extract content between section titles
- extract_sections_new_format: Extract sections from 2022+ format reports
- extract_sections_old_format: Extract sections from 2015-2016 format reports

Usage:
------
    from document_extractor import extract_sections_new_format
    
    # Extract Investment Environment and Economic Overview sections
    investment_docs, economic_docs = extract_sections_new_format("../data/2022/")

Author: MOFCOM Research Team
Version: 1.0.0
"""

import os
import re
from typing import List, Tuple, Dict, Optional


def read_txt_files(folder_path: str) -> Dict[str, str]:
    """
    Read all .txt files from a directory into a dictionary.
    
    Parameters:
    -----------
    folder_path : str
        Path to the directory containing text files
        
    Returns:
    --------
    Dict[str, str]
        A dictionary where:
        - keys are filenames (e.g., "China_2022.txt")
        - values are the full text content of each file
        
    Example:
    --------
    >>> files = read_txt_files("../data/2022/")
    >>> print(list(files.keys())[:3])
    ['Albania_2022.txt', 'Angola_2022.txt', 'Argentina_2022.txt']
    >>> print(len(files['Albania_2022.txt']))
    45678
    
    Notes:
    ------
    - Only reads files with .txt extension
    - Uses UTF-8 encoding
    - Skips files that cannot be read (with error message)
    """
    file_content_dict = {}
    
    for filename in os.listdir(folder_path):
        if filename.endswith('.txt'):
            file_path = os.path.join(folder_path, filename)
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                file_content_dict[filename] = content
            except Exception as e:
                print(f"[ERROR] Failed to read {filename}: {e}")
    
    return file_content_dict


def extract_table_of_contents(
    filename: str, 
    match_level: int = 1
) -> List[Tuple[str, str, int]]:
    """
    Extract table of contents from a document file.
    
    This function parses the TOC structure from MOFCOM reports, extracting
    chapter/section numbers, titles, and page numbers.
    
    Parameters:
    -----------
    filename : str
        Path to the text file to parse
        
    match_level : int, optional (default=1)
        The heading level to extract:
        - 1: First level (e.g., "1.", "2.")
        - 2: Second level (e.g., "1.1", "2.1")
        - 3: Third level (e.g., "1.1.1", "2.1.1")
        
    Returns:
    --------
    List[Tuple[str, str, int]]
        A list of tuples, each containing:
        - level (str): The section number (e.g., "1.", "2.")
        - title (str): The section title
        - page (int): The page number
        
    Example:
    --------
    >>> toc = extract_table_of_contents("../data/2022/China_2022.txt")
    >>> print(toc[:3])
    [('1.', 'Country Overview', 3), ('2.', 'Economic Overview', 15), ...]
    
    Notes:
    ------
    - Assumes TOC starts with "1.Country Overview" (or similar markers)
    - Stops parsing at "Afterword" marker
    - Handles various TOC formatting styles
    """
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.readlines()
    
    toc = []
    in_toc = False
    
    # TOC start markers (Chinese)
    toc_start_markers = ["1.国家概况", "1.地区概况", "1.台湾概况", "导言"]
    # TOC end marker
    toc_end_marker = "后记"
    
    for line in content:
        line = line.replace(' ', '')
        
        # Check if we've reached the TOC
        if any(marker in line for marker in toc_start_markers):
            in_toc = True
            continue
        
        if in_toc:
            # Check for end of TOC
            if toc_end_marker in line:
                break
            
            # Match patterns based on level
            match = None
            if match_level == 3:
                match = re.match(
                    r'(\d+(?:\.\d+\.\d+))([^\d\.]+?)\.*[·\.]*\.*(\d+)', 
                    line.strip()
                )
            elif match_level == 2:
                match = re.match(
                    r'(\d+(?:\.\d+))([^\d\.]+?)\.*[·\.]*\.*(\d+)', 
                    line.strip()
                )
            elif match_level == 1:
                match = re.match(
                    r'(\d+\.)([^\d\.]+?)\.*[·\.]*\.*(\d+)', 
                    line.strip()
                )
            
            if match:
                level = match.group(1)
                title = match.group(2).strip()
                page = int(match.group(3))
                toc.append((level, title, page))
    
    return toc


def extract_content_between_titles(
    content: str, 
    titles: List[Tuple[str, str, int]]
) -> List[Tuple[str, str]]:
    """
    Extract text content between consecutive section titles.
    
    This function finds the position of each title in the content and
    extracts the text between consecutive titles.
    
    Parameters:
    -----------
    content : str
        The full document text content
        
    titles : List[Tuple[str, str, int]]
        TOC entries from extract_table_of_contents()
        
    Returns:
    --------
    List[Tuple[str, str]]
        A list of tuples, each containing:
        - title (str): The section identifier (e.g., "1. Country Overview")
        - content (str): The text content of that section
        
    Example:
    --------
    >>> toc = extract_table_of_contents("report.txt")
    >>> sections = extract_content_between_titles(full_text, toc)
    >>> for title, content in sections:
    ...     print(f"{title}: {len(content)} characters")
    
    Notes:
    ------
    - Uses second occurrence of title (first is in TOC, second is actual heading)
    - Stops at "Appendix" marker if present
    - Removes spaces from content for matching
    """
    content = content.replace(' ', '')
    title_positions = []
    
    # Find positions of all titles
    for level, title, page in titles:
        search_title = f"{level}{title}"
        positions = [m.start() for m in re.finditer(re.escape(search_title), content)]
        
        if positions:
            # Use second occurrence (first is in TOC)
            if len(positions) > 1:
                title_positions.append((f"{level} {title}", positions[1]))
            else:
                title_positions.append((f"{level} {title}", positions[0]))
        else:
            print(f"[WARNING] Title not found: '{search_title}'")
    
    # Extract content between consecutive titles
    char_counts = []
    
    for i in range(len(title_positions) - 1):
        current_title, current_position = title_positions[i]
        next_title, next_position = title_positions[i + 1]
        segment = content[current_position:next_position]
        char_counts.append((current_title, segment))
    
    # Handle last title (stop at "Appendix" if present)
    if title_positions:
        last_title, last_position = title_positions[-1]
        appendix_match = re.search(r'附录', content[last_position:])
        if appendix_match:
            appendix_index = last_position + appendix_match.start()
            last_segment = content[last_position:appendix_index]
        else:
            last_segment = content[last_position:]
        char_counts.append((last_title, last_segment))
    
    return char_counts


def extract_sections_new_format(
    folder_path: str,
    verbose: bool = True
) -> Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]:
    """
    Extract Investment Environment and Economic Overview sections from 2022+ format reports.
    
    This function processes all text files in a folder, extracting the
    "Investment Environment" and "Economic Overview" sections based on
    TOC structure.
    
    Parameters:
    -----------
    folder_path : str
        Path to the folder containing text files (e.g., "../data/2022/")
        
    verbose : bool, optional (default=True)
        If True, print progress messages
        
    Returns:
    --------
    Tuple[List[Tuple[str, str]], List[Tuple[str, str]]]
        A tuple containing two lists:
        - investment_docs: List of (filename, content) for Investment Environment
        - economic_docs: List of (filename, content) for Economic Overview
        
    Example:
    --------
    >>> investment, economic = extract_sections_new_format("../data/2022/")
    >>> print(f"Investment docs: {len(investment)}")
    >>> print(f"Economic docs: {len(economic)}")
    Investment docs: 105
    Economic docs: 105
    
    Notes:
    ------
    - Looks for sections containing "投资环境" (Investment Environment)
    - Looks for sections containing "经济概况" (Economic Overview)
    - Skips files where sections cannot be found
    """
    files = read_txt_files(folder_path)
    
    investment_docs = []
    economic_docs = []
    
    # Section title patterns (Chinese)
    investment_pattern = r"投资环境"
    economic_pattern = r"经济概况"
    
    for filename, content in files.items():
        try:
            # Extract TOC
            toc = extract_table_of_contents(folder_path + filename, match_level=1)
            
            # Extract sections
            sections = extract_content_between_titles(content, toc)
            
            # Find matching sections
            for title, section_content in sections:
                if re.search(investment_pattern, title):
                    investment_docs.append((filename, section_content))
                elif re.search(economic_pattern, title):
                    economic_docs.append((filename, section_content))
                    
        except Exception as e:
            if verbose:
                print(f"[WARNING] Failed to process {filename}: {e}")
    
    if verbose:
        print(f"[INFO] Extracted {len(investment_docs)} Investment Environment sections")
        print(f"[INFO] Extracted {len(economic_docs)} Economic Overview sections")
    
    return investment_docs, economic_docs


def extract_sections_old_format(
    directory: str,
    target_title_regex: str,
    next_title_regex: str,
    encoding: str = 'utf-8',
    verbose: bool = True
) -> List[Tuple[str, str]]:
    """
    Extract sections from 2015-2016 format reports using regex patterns.
    
    This function is designed for older format reports where section
    boundaries are identified by specific title patterns.
    
    Parameters:
    -----------
    directory : str
        Path to the directory containing text files
        
    target_title_regex : str
        Regex pattern to match the start of the target section
        Example: r'对外资的吸引力有多大' (How attractive is foreign investment)
        
    next_title_regex : str
        Regex pattern to match the start of the next section
        Example: r'外国投资合作的法规和政策有哪些' (What are the regulations)
        
    encoding : str, optional (default='utf-8')
        File encoding to use
        
    verbose : bool, optional (default=True)
        If True, print progress and error messages
        
    Returns:
    --------
    List[Tuple[str, str]]
        A list of tuples, each containing:
        - filename (str): The source filename
        - content (str): The extracted section content (whitespace removed)
        
    Example:
    --------
    >>> docs = extract_sections_old_format(
    ...     directory="../data/2016_ocr/",
    ...     target_title_regex=r'对外资的吸引力有多大',
    ...     next_title_regex=r'外国投资合作的法规和政策有哪些'
    ... )
    >>> print(f"Extracted {len(docs)} documents")
    Extracted 76 documents
    
    Notes:
    ------
    - Uses second occurrence of each pattern (first is in TOC)
    - Removes all whitespace from extracted content
    - Reports files where patterns are not found
    
    Algorithm:
    ----------
    1. Find target_title_regex's second occurrence -> start position
    2. Find next_title_regex's second occurrence -> end position
    3. Extract content between start and end
    4. Remove all whitespace characters
    """
    results = []
    
    for filename in os.listdir(directory):
        if not filename.endswith('.txt'):
            continue
        
        filepath = os.path.join(directory, filename)
        try:
            with open(filepath, 'r', encoding=encoding) as f:
                full_text = f.read()
        except Exception as e:
            if verbose:
                print(f"[ERROR] Failed to read {filename}: {e}")
            continue
        
        # Compile regex patterns
        target_pattern = re.compile(target_title_regex)
        next_pattern = re.compile(next_title_regex)
        
        # Find second occurrence of target title
        target_matches = list(target_pattern.finditer(full_text))
        if len(target_matches) < 2:
            if verbose:
                print(f"[SKIP] {filename}: Target pattern found < 2 times")
            continue
        start_match = target_matches[1]
        start_idx = start_match.start()
        
        # Find second occurrence of next title
        next_matches = list(next_pattern.finditer(full_text))
        if len(next_matches) < 2:
            if verbose:
                print(f"[SKIP] {filename}: Next pattern found < 2 times")
            continue
        end_match = next_matches[1]
        end_idx = end_match.start()
        
        # Validate positions
        if end_idx <= start_idx:
            if verbose:
                print(f"[SKIP] {filename}: Invalid section boundaries")
            continue
        
        # Extract and clean content
        raw_content = full_text[start_idx + len(start_match.group(0)):end_idx]
        cleaned_content = re.sub(r'[\s\n\r\t]+', '', raw_content)
        
        results.append((filename, cleaned_content))
    
    if verbose:
        print(f"[INFO] Successfully extracted {len(results)} documents from {directory}")
    
    return results


def get_document_stats(documents: List[Tuple[str, str]]) -> pd.DataFrame:
    """
    Generate statistics for a list of documents.
    
    Parameters:
    -----------
    documents : List[Tuple[str, str]]
        List of (filename, content) tuples
        
    Returns:
    --------
    pd.DataFrame
        A DataFrame with columns:
        - Filename: Document filename
        - Characters: Number of characters
        - Words (approx): Approximate word count (chars / 2 for Chinese)
        
    Example:
    --------
    >>> stats = get_document_stats(documents)
    >>> print(stats.describe())
    """
    import pandas as pd
    
    data = []
    for filename, content in documents:
        data.append({
            'Filename': filename,
            'Characters': len(content),
            'Words (approx)': len(content) // 2  # Rough estimate for Chinese
        })
    
    return pd.DataFrame(data)


if __name__ == "__main__":
    print("Document Extraction Module")
    print("=" * 50)
    print("\nAvailable functions:")
    print("  - read_txt_files(folder_path)")
    print("  - extract_table_of_contents(filename, match_level)")
    print("  - extract_sections_new_format(folder_path)")
    print("  - extract_sections_old_format(directory, target_regex, next_regex)")
    print("\nExample usage:")
    print("""
    from document_extractor import extract_sections_new_format
    
    # Extract from 2022 data
    investment, economic = extract_sections_new_format("../data/2022/")
    
    print(f"Investment sections: {len(investment)}")
    print(f"Economic sections: {len(economic)}")
    """)

