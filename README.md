# MOFCOM TF-IDF Analysis Project

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A Python toolkit for analyzing **Ministry of Commerce (MOFCOM) Country Investment Guide** reports using TF-IDF (Term Frequency-Inverse Document Frequency) analysis based on predefined topic keywords.

## 📋 Overview

This project enables researchers to:
- Extract specific sections from OCR-processed investment guide reports
- Calculate TF-IDF scores for 16 predefined topics across multiple countries
- Compare topic emphasis changes between different years (e.g., 2015 vs 2023)
- Generate publication-ready visualizations

## 🚀 Quick Start

### One-Click Execution

```bash
# Navigate to code directory
cd MOFCOM_clean/code

# Run complete analysis pipeline
python main.py
```

This will:
1. Process all years (2015, 2016, 2022, 2023)
2. Calculate TF-IDF scores for all topics
3. Generate comparison visualizations
4. Save all results to `data/tfidf_result/`

### Command Line Options

```bash
# Process specific years only
python main.py --years 2022 2023

# Skip visualization generation
python main.py --skip-viz

# Show keyword definitions
python main.py --show-keywords

# Quiet mode (less output)
python main.py --quiet
```

## 📁 Project Structure

```
MOFCOM_clean/
├── code/                           # Source code
│   ├── main.py                     # Main entry point (one-click execution)
│   ├── tfidf_analysis.py           # TF-IDF calculation functions
│   ├── document_extractor.py       # Section extraction utilities
│   ├── topic_keywords.py           # Topic keyword definitions
│   ├── visualization.py            # Chart generation functions
│   └── cn_stopwords.txt            # Chinese stopwords list
│
├── data/                           # Data files
│   ├── 2015_ocr/                   # 2015 OCR text files (77 files)
│   ├── 2016_ocr/                   # 2016 OCR text files (81 files)
│   ├── 2022/                       # 2022 OCR text files (106 files)
│   ├── 2023/                       # 2023 OCR text files (123 files)
│   └── tfidf_result/               # Output files
│       ├── tfidf_2015_scores.xlsx
│       ├── tfidf_2016_scores.xlsx
│       ├── tfidf_2022_scores.xlsx
│       ├── tfidf_2023_scores.xlsx
│       ├── change_summary.xlsx
│       └── img/                    # Visualization images
│
└── README.md                       # This file
```

## 📊 Topic Keywords

The analysis covers **16 topics** organized into two categories:

### Investment Environment Topics (7)

| Topic | Sample Keywords |
|-------|-----------------|
| Foreign Exchange | 外汇, 货币, 汇率, 央行, 兑换 |
| Cost | 最低工资, 电价, 水价, 租金, 成本 |
| Labor | 劳动力, 员工, 失业率, 就业, 雇主 |
| Financing Environment | 银行, 贷款, 融资, 金融, 利率 |
| Policy Environment | 监管, 稳定, 政策 |
| World Bank | 世界银行 |
| Chinese Banks | 中国工商银行, 中国银行, ... |

### Economic Overview Topics (9)

| Topic | Sample Keywords |
|-------|-----------------|
| Infrastructure | 铁路, 机场, 公路, 港口, 电力 |
| Digital Infrastructure | 通信, 网络, 电信, 互联网 |
| Natural Resources | 矿业, 黄金, 铁, 铜, 稀土 |
| Energy | 石油, 天然气, 煤, 原油 |
| Renewable Energy | 太阳能, 光伏, 绿色, 清洁 |
| USA | 美国 |
| Trade | 出口, 进口, 贸易, 货物 |
| Finance | 债务, 外债 |
| Other Players | 世界银行, 国际货币基金组织 |

## 🔧 Module Reference

### `main.py` - Main Execution Script

The one-click solution for running the complete pipeline.

```python
# Run from command line
python main.py

# Or import in Python
from main import process_year_new_format, run_visualization
```

### `tfidf_analysis.py` - TF-IDF Calculation

Core functions for TF-IDF analysis.

```python
from tfidf_analysis import analyze_documents, save_results
from topic_keywords import get_all_keywords

# Prepare documents as (filename, content) tuples
documents = [("country_2022.txt", "document text..."), ...]

# Run analysis
df = analyze_documents(documents, get_all_keywords())

# Save results
save_results(df, "output.xlsx")
```

**Key Functions:**
- `calculate_raw_frequencies(documents, keywords)` - Count keyword occurrences
- `calculate_tfidf(counts, num_docs, topics)` - Compute TF-IDF scores
- `analyze_documents(documents, keywords)` - Complete analysis pipeline

### `document_extractor.py` - Section Extraction

Functions for extracting specific sections from reports.

```python
from document_extractor import extract_sections_new_format

# Extract from 2022+ format
investment_docs, economic_docs = extract_sections_new_format("../data/2022/")
```

**Key Functions:**
- `read_txt_files(folder_path)` - Read all .txt files from directory
- `extract_table_of_contents(filename)` - Parse TOC structure
- `extract_sections_new_format(folder_path)` - Extract from 2022+ format
- `extract_sections_old_format(directory, target_regex, next_regex)` - Extract from 2015-2016 format

### `visualization.py` - Visualization

Functions for generating comparison charts.

```python
from visualization import compare_years_and_visualize

# Generate all visualizations
compare_years_and_visualize(
    file_new="../data/tfidf_result/tfidf_2023_scores.xlsx",
    file_old="../data/tfidf_result/tfidf_2015_scores.xlsx",
    output_dir="../data/tfidf_result/img/"
)
```

**Key Functions:**
- `plot_dumbbell_chart(changes, topic)` - Dumbbell comparison chart
- `plot_bar_chart(changes, topic)` - Horizontal bar chart
- `plot_heatmap(changes)` - Full heatmap of all topics
- `compare_years_and_visualize(...)` - Complete visualization pipeline

### `topic_keywords.py` - Keyword Definitions

All topic keyword configurations.

```python
from topic_keywords import (
    TOPIC_KEYWORDS_ECONOMIC,
    TOPIC_KEYWORDS_INVESTMENT,
    get_all_keywords,
    print_keyword_summary
)

# Get all keywords
keywords = get_all_keywords()

# Print summary
print_keyword_summary()
```

## 📈 Output Examples

### TF-IDF Score Table

| Document | Infrastructure | Digital Infra | Energy | Trade | ... |
|----------|----------------|---------------|--------|-------|-----|
| China_2023.txt | 0.245 | 0.132 | 0.087 | 0.156 | ... |
| India_2023.txt | 0.198 | 0.089 | 0.234 | 0.178 | ... |

### Visualization Types

1. **Dumbbell Chart**: Shows score changes for top-changing countries
2. **Bar Chart**: Horizontal bars showing positive/negative changes
3. **Heatmap**: All topics × all countries change matrix
4. **Grouped Bar**: Side-by-side comparison of two years

## 📦 Requirements

```
pandas>=1.3.0
numpy>=1.20.0
matplotlib>=3.4.0
seaborn>=0.11.0
openpyxl>=3.0.0
```

Install all requirements:

```bash
pip install pandas numpy matplotlib seaborn openpyxl
```

## 🔬 Methodology

### TF-IDF Formula

The project uses smoothed TF-IDF:

```
TF = count(topic_keywords) / total_keyword_count
IDF = log((1 + N) / (1 + df)) + 1
TF-IDF = TF × IDF
```

Where:
- `N` = total number of documents
- `df` = document frequency (number of docs containing the topic)
- `+1` smoothing prevents division by zero

### Section Extraction

**2022+ Format:**
- Parse table of contents from document
- Locate "Investment Environment" (投资环境) section
- Locate "Economic Overview" (经济概况) section
- Extract text between section boundaries

**2015-2016 Format:**
- Use regex patterns to find section titles
- Extract content between target section and next section

## 📝 License

MIT License - See LICENSE file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)
3. Commit changes (`git commit -am 'Add new feature'`)
4. Push to branch (`git push origin feature/new-feature`)
5. Create Pull Request

## 📧 Contact

For questions or issues, please open a GitHub issue.
