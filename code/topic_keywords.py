"""
Topic Keywords Configuration
============================

This module contains all topic keyword definitions used for TF-IDF analysis
of MOFCOM (Ministry of Commerce) country investment guides.

The keywords are organized into two main categories:
1. Economic Overview Topics (TOPIC_KEYWORDS_ECONOMIC)
2. Investment Environment Topics (TOPIC_KEYWORDS_INVESTMENT)

Usage:
------
    from topic_keywords import TOPIC_KEYWORDS_ECONOMIC, TOPIC_KEYWORDS_INVESTMENT, get_all_keywords

    # Get all keywords combined
    all_keywords = get_all_keywords()

    # Access specific topic keywords
    infrastructure_keywords = TOPIC_KEYWORDS_ECONOMIC["Infrastructure"]

Author: MOFCOM Research Team
Version: 1.0.0
"""

# =============================================================================
# ECONOMIC OVERVIEW TOPIC KEYWORDS
# =============================================================================
# These keywords are used to analyze the "Economic Overview" section of reports

TOPIC_KEYWORDS_ECONOMIC = {
    "Infrastructure": [
        "铁路",      # railway
        "基础设施",   # infrastructure
        "机场",      # airport
        "公路",      # highway
        "港口",      # port
        "发电",      # power generation
        "电力",      # electricity
        "交通",      # transportation
        "航空",      # aviation
        "高速公路",   # expressway
        "电网",      # power grid
        "道路",      # road
        "码头",      # dock
        "集装箱",    # container
        "电站",      # power station
        "地铁",      # subway
        "水电站",    # hydropower station
        "水电",      # hydropower
        "建筑",      # construction
        "铁路网",    # railway network
        "输电",      # power transmission
        "管道",      # pipeline
    ],
    
    "Digital Infrastructure": [
        "通信",      # communication
        "网络",      # network
        "电信",      # telecommunications
        "数字",      # digital
        "数字化",    # digitalization
        "互联网",    # internet
        "电子",      # electronic
        "研发",      # R&D
        "宽带",      # broadband
        "电信公司",   # telecom company
    ],
    
    "Natural Resources": [
        "矿业",      # mining
        "黄金",      # gold
        "金",        # gold
        "银",        # silver
        "铂",        # platinum
        "钯",        # palladium
        "铁",        # iron
        "铜",        # copper
        "铝",        # aluminum
        "锌",        # zinc
        "铅",        # lead
        "镍",        # nickel
        "锡",        # tin
        "钴",        # cobalt
        "锰",        # manganese
        "锰矿",      # manganese ore
        "钛",        # titanium
        "铬",        # chromium
        "钨",        # tungsten
        "钼",        # molybdenum
        "稀土",      # rare earth
        "锂",        # lithium
        "铀",        # uranium
        "铌",        # niobium
        "钽",        # tantalum
        "铍",        # beryllium
        "锆",        # zirconium
        "铟",        # indium
        "镓",        # gallium
        "锗",        # germanium
        "硒",        # selenium
        "碲",        # tellurium
        "镧",        # lanthanum
        "铈",        # cerium
        "钕",        # neodymium
        "石灰石",    # limestone
        "砂石",      # sand and gravel
        "粘土",      # clay
        "石膏",      # gite
        "磷矿",      # phosphate ore
        "钾盐",      # potash
        "岩盐",      # rock salt
        "重晶石",    # baite
        "萤石",      # fluorite
    ],
    
    "Energy": [
        "石油",      # petroleum
        "油气",      # oil and gas
        "原油",      # crude oil
        "燃料",      # fuel
        "天然气",    # natural gas
        "煤",        # coal
    ],
    
    "Renewable Energy": [
        "再生能源",   # renewable energy
        "绿色",      # green
        "太阳能",    # solar energy
        "清洁",      # clean
        "光伏",      # photovoltaic
    ],
    
    "USA": [
        "美国",      # United States
    ],
    
    "Trade": [
        "出口",      # export
        "航线",      # shipping route
        "出口额",    # export volume
        "货物",      # goods
        "贸易",      # trade
        "进口",      # import
    ],
    
    "Finance": [
        "债务",      # debt
        "外债",      # external debt
    ],
    
    "Other Players": [
        "世界银行",           # World Bank
        "国际货币基金组织",    # IMF
    ],
}

# =============================================================================
# INVESTMENT ENVIRONMENT TOPIC KEYWORDS
# =============================================================================
# These keywords are used to analyze the "Investment Environment" section

TOPIC_KEYWORDS_INVESTMENT = {
    "Foreign Exchange": [
        "外汇",      # foreign exchange
        "货币",      # currency
        "汇率",      # exchange rate
        "中央银行",   # central bank
        "兑换",      # exchange
        "央行",      # central bank (abbrev)
        "汇出",      # remittance
        "外币",      # foreign currency
    ],
    
    "Cost": [
        "最低工资",   # minimum wage
        "天然气",    # natural gas
        "水泥",      # cement
        "油价格",    # oil price
        "水价",      # water price
        "电价",      # electricity price
        "成本",      # cost
        "缴纳",      # payment
        "用电",      # electricity usage
        "水电",      # utilities
        "租金",      # rent
        "费用",      # fees
        "汽油",      # gasoline
        "柴油",      # diesel
    ],
    
    "Labor": [
        "劳动力",    # labor force
        "最低工资",   # minimum wage
        "劳务",      # labor service
        "员工",      # employees
        "雇员",      # employees
        "雇主",      # employer
        "劳工",      # workers
        "工薪",      # wages
        "失业率",    # unemployment rate
        "就业",      # employment
    ],
    
    "Financing Environment": [
        "银行",      # bank
        "贷款",      # loan
        "融资",      # financing
        "金融",      # finance
        "利率",      # interest rate
        "信贷",      # credit
    ],
    
    "Policy Environment": [
        "监管",      # regulation
        "稳定",      # stability
        "政策",      # policy
    ],
    
    "World Bank": [
        "世界银行",   # World Bank
    ],
    
    "Chinese Banks": [
        "中国工商银行",    # ICBC
        "中国银行",       # Bank of China
        "中国进出口银行",  # Export-Import Bank of China
        "中国农业银行",    # Agricultural Bank of China
        "中国建设银行",    # China Construction Bank
        "中资银行",       # Chinese-funded banks
    ],
}


def get_all_keywords():
    """
    Combine all topic keywords into a single dictionary.
    
    Returns:
        dict: A dictionary containing all topic keywords from both
              economic and investment categories.
    
    Example:
        >>> keywords = get_all_keywords()
        >>> print(list(keywords.keys()))
        ['Infrastructure', 'Digital Infrastructure', ..., 'Chinese Banks']
    """
    return {**TOPIC_KEYWORDS_INVESTMENT, **TOPIC_KEYWORDS_ECONOMIC}


def get_topic_names():
    """
    Get a list of all topic names.
    
    Returns:
        list: A list of all topic names.
    
    Example:
        >>> topics = get_topic_names()
        >>> print(len(topics))
        16
    """
    return list(get_all_keywords().keys())


def print_keyword_summary():
    """
    Print a summary of all topics and their keyword counts.
    
    Example:
        >>> print_keyword_summary()
        === Investment Environment Topics ===
        Foreign Exchange: 8 keywords
        Cost: 14 keywords
        ...
    """
    print("=" * 50)
    print("TOPIC KEYWORDS SUMMARY")
    print("=" * 50)
    
    print("\n--- Investment Environment Topics ---")
    for topic, keywords in TOPIC_KEYWORDS_INVESTMENT.items():
        print(f"  {topic}: {len(keywords)} keywords")
    
    print("\n--- Economic Overview Topics ---")
    for topic, keywords in TOPIC_KEYWORDS_ECONOMIC.items():
        print(f"  {topic}: {len(keywords)} keywords")
    
    total = sum(len(kw) for kw in get_all_keywords().values())
    print(f"\nTotal: {len(get_all_keywords())} topics, {total} keywords")


if __name__ == "__main__":
    print_keyword_summary()

