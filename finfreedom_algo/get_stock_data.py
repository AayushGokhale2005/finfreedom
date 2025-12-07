import yfinance as yf
import csv
import numpy as np
import pandas as pd
import os

SP500_TICKERS = [
    # Technology
    "AAPL",     # Apple Inc.
    "MSFT",     # Microsoft Corp.
    "GOOGL",    # Alphabet Inc.
    "AMZN",     # Amazon.com Inc.
    "NVDA",     # NVIDIA Corp.
    "TSLA",     # Tesla, Inc.
    "META",     # Meta Platforms Inc. 
    
    # Healthcare
    "JNJ",      # Johnson & Johnson
    "UNH",      # UnitedHealth Group Inc.
    "LLY",      # Eli Lilly and Company
    "PFE",      # Pfizer Inc.
    
    # Financials
    "JPM",      # JPMorgan Chase & Co.
    "V",        # Visa Inc.
    "MA",       # Mastercard Inc.
    "BAC",      # Bank of America Corp.
    
    # Consumer Discretionary / Staples
    "WMT",      # Walmart Inc.
    "HD",       # The Home Depot Inc.
    "PG",       # Procter & Gamble Co.
    "KO",       # The Coca-Cola Co.
    "COST",     # Costco Wholesale Corp.
    
    # Energy
    "XOM",      # Exxon Mobil Corp.
    "CVX",      # Chevron Corp.
    
    # Industrials
    "BA",       # The Boeing Co.
    "CAT",      # Caterpillar Inc.
]



def get_single_ticker_fast_info(ticker:str):
    '''
    Docstring for get_single_ticker_fast_info
    
    :param ticker: Description
    :type ticker: str
    Use this method only to test if yfinance is working on your end
    '''
    ticker_object = yf.Ticker(ticker)
    print('-'*10+'DEBUG'+'-'*10)
    print(f'Ticker information for {ticker_object} : ')
    fast_info = ticker_object.get_fast_info()
    for keys in fast_info.keys():
        print(f'{keys} : {fast_info[keys]}')
    print('-'*10)

def get_historical_data_by_tickers(tickers:list,period:str,interval:str):
    '''
    Docstring for get_historical_data_by_tickers
    
    :param tickers: Contains list of tickers
    :type tickers: list
    :param period: time period
    :type period: str
    :param interval: interval of stock trading
    :type interval: str
    '''
    
    for ticker in tickers:
        ticker_obj = yf.Tickers(ticker)
        data = ticker_obj.download(period=period,interval=interval,progress=False)
        print('-'*100)
        print('BASIC INFO ')
        print(data.head())
        print('-'*100)
        print('STATISTICS')
        print(data.describe())
        print('-'*100)
        file = f'{ticker}_historical_data.csv'
        store_csv_file(data,file,ticker)
    

def store_csv_file(data:pd.DataFrame,filename:str,ticker:str):
    '''
    Docstring for store_csv_file
    
    :param data: Description
    :type data: pd.DataFrame
    :param filename: Description
    :type filename: str
    :param ticker: Description
    :type ticker: str
    helper method to 
    '''
    foldername = 'training_data'
    fullpath = os.path.join(foldername,filename)
    try:
        data.to_csv(fullpath,index=True)
        print('file saved for '+ticker)
    except Exception as e:
        print('No data . ERROR MESSSAGE'+e)

#ticker_wise_computation

   
'''
ONLY RUN IF YOU WANT TO ADD MORE TRAINING DATA
'''
#stocks=get_historical_data_by_tickers(SP500_TICKERS,'10y','1d')
