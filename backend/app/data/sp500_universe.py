"""
S&P 500 Stock Universe
Contains the list of S&P 500 stocks for the FinFreedom platform
"""

SP500_TICKERS = [
    # Technology
    'AAPL', 'MSFT', 'GOOGL', 'GOOG', 'AMZN', 'META', 'TSLA', 'NVDA', 'AVGO', 'ORCL',
    'ADBE', 'CRM', 'CSCO', 'ACN', 'INTC', 'AMD', 'IBM', 'QCOM', 'TXN', 'INTU',
    'NOW', 'AMAT', 'MU', 'ADI', 'LRCX', 'KLAC', 'SNPS', 'CDNS', 'MCHP', 'FTNT',
    
    # Financial Services
    'JPM', 'BAC', 'WFC', 'GS', 'MS', 'BLK', 'C', 'SCHW', 'CB', 'PNC',
    'USB', 'TFC', 'BK', 'AXP', 'COF', 'MMC', 'AON', 'ICE', 'CME', 'SPGI',
    
    # Healthcare
    'UNH', 'JNJ', 'LLY', 'ABBV', 'MRK', 'PFE', 'TMO', 'ABT', 'DHR', 'BMY',
    'AMGN', 'ISRG', 'VRTX', 'GILD', 'CVS', 'CI', 'ELV', 'MCK', 'HCA', 'REGN',
    
    # Consumer Discretionary
    'AMZN', 'TSLA', 'HD', 'MCD', 'NKE', 'LOW', 'SBUX', 'TGT', 'TJX', 'BKNG',
    'CMG', 'MAR', 'GM', 'F', 'ORLY', 'AZO', 'YUM', 'DHI', 'LEN', 'ROST',
    
    # Consumer Staples
    'WMT', 'PG', 'KO', 'PEP', 'COST', 'PM', 'MO', 'MDLZ', 'CL', 'GIS',
    'KMB', 'STZ', 'SYY', 'KHC', 'HSY', 'K', 'CAG', 'CPB', 'CHD', 'CLX',
    
    # Energy
    'XOM', 'CVX', 'COP', 'SLB', 'EOG', 'MPC', 'PSX', 'VLO', 'OXY', 'HAL',
    'WMB', 'KMI', 'HES', 'DVN', 'BKR', 'FANG', 'EQT', 'TRGP', 'LNG', 'OKE',
    
    # Industrials
    'BA', 'CAT', 'HON', 'UNP', 'RTX', 'UPS', 'LMT', 'DE', 'GE', 'MMM',
    'ETN', 'ITW', 'PH', 'EMR', 'CSX', 'NSC', 'FDX', 'WM', 'GD', 'NOC',
    
    # Communication Services
    'META', 'GOOGL', 'GOOG', 'NFLX', 'DIS', 'CMCSA', 'T', 'VZ', 'TMUS', 'CHTR',
    'EA', 'TTWO', 'NWSA', 'NWS', 'MTCH', 'PARA', 'OMC', 'IPG', 'FOX', 'FOXA',
    
    # Utilities
    'NEE', 'DUK', 'SO', 'D', 'AEP', 'EXC', 'SRE', 'XEL', 'PEG', 'ED',
    'WEC', 'ES', 'AWK', 'DTE', 'PPL', 'AEE', 'CMS', 'EIX', 'FE', 'ETR',
    
    # Real Estate
    'PLD', 'AMT', 'CCI', 'EQIX', 'PSA', 'SPG', 'O', 'DLR', 'WELL', 'AVB',
    'EQR', 'VTR', 'SBAC', 'WY', 'MAA', 'ARE', 'INVH', 'ESS', 'UDR', 'EXR',
    
    # Materials
    'LIN', 'APD', 'SHW', 'ECL', 'FCX', 'NEM', 'DOW', 'DD', 'PPG', 'NUE',
    'VMC', 'MLM', 'ALB', 'CTVA', 'IFF', 'CE', 'EMN', 'CF', 'MOS', 'FMC',
    
    # Payment & Financial Tech
    'V', 'MA', 'PYPL', 'FISV', 'FIS', 'ADP', 'PAYX', 'GPN', 'TROW', 'BEN',
    
    # Additional Major Companies
    'ABNB', 'ADSK', 'AIG', 'ALL', 'ANET', 'ANSS', 'APH', 'APTV', 'ATVI', 'BALL',
    'BBY', 'BIIB', 'BKR', 'BWA', 'BXP', 'CCL', 'CBRE', 'CDNS', 'CDW', 'CERN',
    'CF', 'CHRW', 'CINF', 'CLX', 'CNC', 'CNP', 'CPT', 'CTLT', 'CTSH', 'CTVA',
    'CVX', 'CZR', 'DAL', 'DD', 'DFS', 'DG', 'DGX', 'DISH', 'DLR', 'DLTR',
    'DOV', 'DPZ', 'DRE', 'DVA', 'DVN', 'DXC', 'DXCM', 'EFX', 'EIX', 'EL',
    'EMN', 'ENPH', 'EPAM', 'EQIX', 'EQR', 'EQT', 'ES', 'ESS', 'ETN', 'ETR',
    'EVRG', 'EW', 'EXC', 'EXPD', 'EXPE', 'EXR', 'F', 'FANG', 'FAST', 'FBHS',
    'FCX', 'FDS', 'FDX', 'FE', 'FFIV', 'FIS', 'FISV', 'FITB', 'FLT', 'FMC',
    'FOX', 'FOXA', 'FRC', 'FRT', 'FTNT', 'FTV', 'GD', 'GE', 'GILD', 'GIS',
    'GL', 'GLW', 'GM', 'GNRC', 'GOOG', 'GOOGL', 'GPC', 'GPN', 'GRMN', 'GS',
    'GWW', 'HAL', 'HAS', 'HBAN', 'HCA', 'HD', 'HES', 'HIG', 'HII', 'HLT',
    'HOLX', 'HON', 'HPE', 'HPQ', 'HRL', 'HSIC', 'HST', 'HSY', 'HUBB', 'HUM',
    'HWM', 'IBM', 'ICE', 'IDXX', 'IEX', 'IFF', 'ILMN', 'INCY', 'INTC', 'INTU',
    'INVH', 'IP', 'IPG', 'IQV', 'IR', 'IRM', 'ISRG', 'IT', 'ITW', 'IVZ',
    'J', 'JBHT', 'JBL', 'JCI', 'JKHY', 'JNJ', 'JNPR', 'JPM', 'K', 'KEY',
    'KEYS', 'KHC', 'KIM', 'KLAC', 'KMB', 'KMI', 'KMX', 'KO', 'KR', 'L',
    'LDOS', 'LEN', 'LH', 'LHX', 'LIN', 'LKQ', 'LLY', 'LMT', 'LNC', 'LNT',
    'LOW', 'LRCX', 'LUMN', 'LUV', 'LVS', 'LW', 'LYB', 'LYV', 'MA', 'MAA',
    'MAR', 'MAS', 'MCD', 'MCHP', 'MCK', 'MCO', 'MDLZ', 'MDT', 'MET', 'META',
    'MGM', 'MHK', 'MKC', 'MKTX', 'MLM', 'MMC', 'MMM', 'MNST', 'MO', 'MOH',
    'MOS', 'MPC', 'MPWR', 'MRK', 'MRNA', 'MRO', 'MS', 'MSCI', 'MSFT', 'MSI',
    'MTB', 'MTCH', 'MTD', 'MU', 'NCLH', 'NDAQ', 'NDSN', 'NEE', 'NEM', 'NFLX',
    'NI', 'NKE', 'NOC', 'NOW', 'NRG', 'NSC', 'NTAP', 'NTRS', 'NUE', 'NVDA',
    'NVR', 'NWL', 'NWS', 'NWSA', 'NXPI', 'O', 'ODFL', 'OGN', 'OKE', 'OMC',
    'ON', 'ORCL', 'ORLY', 'OTIS', 'OXY', 'PARA', 'PAYC', 'PAYX', 'PCAR', 'PCG',
    'PEAK', 'PEG', 'PEP', 'PFE', 'PFG', 'PG', 'PGR', 'PH', 'PHM', 'PKG',
    'PKI', 'PLD', 'PM', 'PNC', 'PNR', 'PNW', 'POOL', 'PPG', 'PPL', 'PRU',
    'PSA', 'PSX', 'PTC', 'PWR', 'PXD', 'PYPL', 'QCOM', 'QRVO', 'RCL', 'RE',
    'REG', 'REGN', 'RF', 'RHI', 'RJF', 'RL', 'RMD', 'ROK', 'ROL', 'ROP',
    'ROST', 'RSG', 'RTX', 'SBAC', 'SBUX', 'SCHW', 'SEDG', 'SEE', 'SHW', 'SIVB',
    'SJM', 'SLB', 'SNA', 'SNPS', 'SO', 'SPG', 'SPGI', 'SRE', 'STE', 'STT',
    'STX', 'STZ', 'SWK', 'SWKS', 'SYF', 'SYK', 'SYY', 'T', 'TAP', 'TDG',
    'TDY', 'TECH', 'TEL', 'TER', 'TFC', 'TFX', 'TGT', 'TJX', 'TMO', 'TMOS',
    'TPR', 'TRGP', 'TRMB', 'TROW', 'TRV', 'TSCO', 'TSLA', 'TSN', 'TT', 'TTWO',
    'TXN', 'TXT', 'TYL', 'UAL', 'UDR', 'UHS', 'ULTA', 'UNH', 'UNP', 'UPS',
    'URI', 'USB', 'V', 'VFC', 'VICI', 'VLO', 'VMC', 'VRSK', 'VRSN', 'VRTX',
    'VTR', 'VTRS', 'VZ', 'WAB', 'WAT', 'WBA', 'WBD', 'WDC', 'WEC', 'WELL',
    'WFC', 'WHR', 'WM', 'WMB', 'WMT', 'WRB', 'WRK', 'WST', 'WTW', 'WY',
    'WYNN', 'XEL', 'XOM', 'XRAY', 'XYL', 'YUM', 'ZBH', 'ZBRA', 'ZION', 'ZTS'
]

# Remove duplicates and sort
SP500_TICKERS = sorted(list(set(SP500_TICKERS)))

# Popular/Most Traded S&P 500 Stocks for Quick Access
POPULAR_SP500 = [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'BRK.B', 'JPM', 'JNJ',
    'V', 'WMT', 'PG', 'MA', 'HD', 'BAC', 'DIS', 'ADBE', 'CRM', 'NFLX',
    'PFE', 'KO', 'PEP', 'CSCO', 'INTC', 'AVGO', 'ABT', 'TMO', 'XOM', 'CVX'
]

# Sector Mapping
SP500_SECTORS = {
    'Technology': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'AVGO', 'ORCL', 'ADBE', 'CRM'],
    'Financial': ['JPM', 'BAC', 'WFC', 'GS', 'MS', 'BLK', 'C', 'SCHW', 'CB', 'AXP'],
    'Healthcare': ['UNH', 'JNJ', 'LLY', 'ABBV', 'MRK', 'PFE', 'TMO', 'ABT', 'DHR', 'BMY'],
    'Consumer': ['WMT', 'HD', 'MCD', 'NKE', 'PG', 'KO', 'COST', 'SBUX', 'TGT', 'LOW'],
    'Energy': ['XOM', 'CVX', 'COP', 'SLB', 'EOG', 'MPC', 'PSX', 'VLO', 'OXY', 'HAL'],
    'Industrial': ['BA', 'CAT', 'HON', 'UNP', 'RTX', 'UPS', 'LMT', 'DE', 'GE', 'MMM']
}


def is_valid_sp500_ticker(ticker: str) -> bool:
    """Check if ticker is in S&P 500"""
    return ticker.upper() in SP500_TICKERS


def get_sp500_by_sector(sector: str) -> list:
    """Get S&P 500 stocks by sector"""
    return SP500_SECTORS.get(sector, [])


def search_sp500_tickers(query: str, limit: int = 10) -> list:
    """Search S&P 500 tickers using linear hash index for O(1) performance"""
    from app.services.search_index import search_index_manager
    
    query = query.upper()
    
    # Use indexed search if index is initialized
    try:
        results = search_index_manager.search(query, limit)
        if results:
            return [item['ticker'] for item in results]
    except:
        pass
    
    # Fallback to simple search if index not ready
    matches = [t for t in SP500_TICKERS if query in t]
    return matches[:limit]
