"""
Market and commodity data definitions for global financial analytics.
Supports NYSE, international markets, and commodities.
"""

from typing import Dict, List

# NYSE Major Stocks (Top 100 by market cap)
NYSE_MAJOR = [
    # Tech Giants
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "NFLX",
    # Finance
    "JPM", "BAC", "WFC", "GS", "MS", "C", "AXP", "BLK",
    # Healthcare
    "JNJ", "UNH", "PFE", "ABBV", "MRK", "TMO", "ABT", "DHR",
    # Consumer
    "WMT", "HD", "MCD", "NKE", "SBUX", "TGT", "LOW", "COST",
    # Industrial
    "BA", "CAT", "GE", "HON", "UPS", "RTX", "LMT", "DE",
    # Energy
    "XOM", "CVX", "COP", "SLB", "EOG", "MPC", "VLO", "PSX",
    # Telecom
    "VZ", "T", "TMUS", "CMCSA", "DIS", "NFLX",
    # Other Sectors
    "PG", "KO", "PEP", "JPM", "V", "MA", "INTC", "AMD",
    "ORCL", "CRM", "ADBE", "CSCO", "IBM", "QCOM", "AVGO", "TXN",
    "NEE", "DUK", "SO", "AEP", "SRE", "WEC", "ES", "ETR",
    "MO", "PM", "STZ", "TAP", "BF.B", "SAM",
    "SPY", "QQQ", "DIA", "IWM", "VTI",  # ETFs
]

# NASDAQ Major
NASDAQ_MAJOR = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA", "NFLX",
    "AMD", "INTC", "QCOM", "AVGO", "TXN", "MU", "AMAT", "LRCX",
    "ADBE", "CRM", "ORCL", "NOW", "ZM", "DOCU", "TEAM", "SNOW",
    "PYPL", "SQ", "COIN", "HOOD", "SOFI", "AFRM",
]

# East Asian Markets
EAST_ASIA = {
    "Japan": {
        "indices": ["^N225", "^N225E"],  # Nikkei 225
        "stocks": [
            "7203.T",  # Toyota
            "6758.T",  # Sony
            "9984.T",  # SoftBank
            "6098.T",  # Recruit
            "6861.T",  # Keyence
            "6752.T",  # Panasonic
            "8058.T",  # Mitsubishi
            "8306.T",  # Mitsubishi UFJ
            "9434.T",  # SoftBank Group
            "9983.T",  # Fast Retailing
        ],
    },
    "China": {
        "indices": ["000001.SS", "399001.SZ"],  # Shanghai, Shenzhen
        "stocks": [
            "600519.SS",  # Kweichow Moutai
            "000858.SZ",  # Wuliangye
            "600036.SS",  # China Merchants Bank
            "000002.SZ",  # Vanke
            "600887.SS",  # Inner Mongolia Yili
            "000001.SZ",  # Ping An Bank
            "600276.SS",  # Hengrui Pharma
            "002415.SZ",  # Hangzhou Hikvision
        ],
    },
    "South Korea": {
        "indices": ["^KS11"],  # KOSPI
        "stocks": [
            "005930.KS",  # Samsung
            "000660.KS",  # SK Hynix
            "035420.KS",  # Naver
            "051910.KS",  # LG Chem
            "006400.KS",  # Samsung SDI
            "035720.KS",  # Kakao
            "028260.KS",  # Samsung C&T
            "105560.KS",  # KB Financial
        ],
    },
    "Taiwan": {
        "indices": ["^TWII"],  # Taiwan Weighted
        "stocks": [
            "2330.TW",  # TSMC
            "2317.TW",  # Hon Hai (Foxconn)
            "2454.TW",  # MediaTek
            "2308.TW",  # Delta Electronics
            "3008.TW",  # Largan Precision
        ],
    },
    "Hong Kong": {
        "indices": ["^HSI"],  # Hang Seng
        "stocks": [
            "0700.HK",  # Tencent
            "0941.HK",  # China Mobile
            "1299.HK",  # AIA
            "0388.HK",  # HKEX
            "9988.HK",  # Alibaba
        ],
    },
}

# European Markets
EUROPE = {
    "UK": {
        "indices": ["^FTSE"],  # FTSE 100
        "stocks": ["BP.L", "RDSA.L", "HSBA.L", "GSK.L", "AZN.L", "ULVR.L"],
    },
    "Germany": {
        "indices": ["^GDAXI"],  # DAX
        "stocks": ["SAP.DE", "SIE.DE", "ALV.DE", "MUV2.DE", "DBK.DE"],
    },
    "France": {
        "indices": ["^FCHI"],  # CAC 40
        "stocks": ["SAN.PA", "OR.PA", "TTE.PA", "MC.PA", "AIR.PA"],
    },
}

# Commodities
COMMODITIES = {
    "Precious Metals": {
        "Gold": "GC=F",  # Gold Futures
        "Silver": "SI=F",  # Silver Futures
        "Platinum": "PL=F",
        "Palladium": "PA=F",
        "Gold ETF": "GLD",
        "Silver ETF": "SLV",
    },
    "Energy": {
        "Crude Oil (WTI)": "CL=F",
        "Brent Crude": "BZ=F",
        "Natural Gas": "NG=F",
        "Heating Oil": "HO=F",
        "Gasoline": "RB=F",
        "Oil ETF": "USO",
    },
    "Industrial Metals": {
        "Copper": "HG=F",
        "Aluminum": "ALI=F",
        "Zinc": "ZN=F",
        "Nickel": "NI=F",
        "Steel": "STEEL",
    },
    "Agriculture": {
        "Corn": "ZC=F",
        "Wheat": "ZW=F",
        "Soybeans": "ZS=F",
        "Sugar": "SB=F",
        "Coffee": "KC=F",
        "Cotton": "CT=F",
    },
    "Materials": {
        "Silicon": "SILICON",  # May need custom data source
        "Lithium": "LIT",  # Lithium ETF
        "Rare Earth": "REMX",  # Rare Earth ETF
        "Copper ETF": "COPX",
    },
}

# All market categories
MARKET_CATEGORIES = {
    "NYSE Major": NYSE_MAJOR,
    "NASDAQ Major": NASDAQ_MAJOR,
    "East Asia - Japan": EAST_ASIA["Japan"]["stocks"] + EAST_ASIA["Japan"]["indices"],
    "East Asia - China": EAST_ASIA["China"]["stocks"] + EAST_ASIA["China"]["indices"],
    "East Asia - South Korea": EAST_ASIA["South Korea"]["stocks"] + EAST_ASIA["South Korea"]["indices"],
    "East Asia - Taiwan": EAST_ASIA["Taiwan"]["stocks"] + EAST_ASIA["Taiwan"]["indices"],
    "East Asia - Hong Kong": EAST_ASIA["Hong Kong"]["stocks"] + EAST_ASIA["Hong Kong"]["indices"],
    "Europe - UK": EUROPE["UK"]["stocks"] + EUROPE["UK"]["indices"],
    "Europe - Germany": EUROPE["Germany"]["stocks"] + EUROPE["Germany"]["indices"],
    "Europe - France": EUROPE["France"]["stocks"] + EUROPE["France"]["indices"],
    "Commodities - Precious Metals": list(COMMODITIES["Precious Metals"].values()),
    "Commodities - Energy": list(COMMODITIES["Energy"].values()),
    "Commodities - Industrial Metals": list(COMMODITIES["Industrial Metals"].values()),
    "Commodities - Agriculture": list(COMMODITIES["Agriculture"].values()),
    "Commodities - Materials": list(COMMODITIES["Materials"].values()),
}

# Flattened lists for easy access
ALL_NYSE = NYSE_MAJOR
ALL_NASDAQ = NASDAQ_MAJOR
ALL_EAST_ASIA = (
    EAST_ASIA["Japan"]["stocks"]
    + EAST_ASIA["China"]["stocks"]
    + EAST_ASIA["South Korea"]["stocks"]
    + EAST_ASIA["Taiwan"]["stocks"]
    + EAST_ASIA["Hong Kong"]["stocks"]
    + EAST_ASIA["Japan"]["indices"]
    + EAST_ASIA["China"]["indices"]
    + EAST_ASIA["South Korea"]["indices"]
    + EAST_ASIA["Taiwan"]["indices"]
    + EAST_ASIA["Hong Kong"]["indices"]
)
ALL_EUROPE = (
    EUROPE["UK"]["stocks"]
    + EUROPE["Germany"]["stocks"]
    + EUROPE["France"]["stocks"]
    + EUROPE["UK"]["indices"]
    + EUROPE["Germany"]["indices"]
    + EUROPE["France"]["indices"]
)
ALL_COMMODITIES = (
    list(COMMODITIES["Precious Metals"].values())
    + list(COMMODITIES["Energy"].values())
    + list(COMMODITIES["Industrial Metals"].values())
    + list(COMMODITIES["Agriculture"].values())
    + list(COMMODITIES["Materials"].values())
)

ALL_TICKERS = ALL_NYSE + ALL_NASDAQ + ALL_EAST_ASIA + ALL_EUROPE + ALL_COMMODITIES


def get_market_tickers(market: str) -> List[str]:
    """Get tickers for a specific market category."""
    return MARKET_CATEGORIES.get(market, [])


def get_all_tickers() -> List[str]:
    """Get all available tickers."""
    return ALL_TICKERS


def get_commodity_tickers() -> List[str]:
    """Get all commodity tickers."""
    return ALL_COMMODITIES


def get_international_tickers() -> List[str]:
    """Get all international market tickers."""
    return ALL_EAST_ASIA + ALL_EUROPE

