import numpy as np
import pandas as pd
import yfinance as yf
import os
import csv
from get_stock_data import SP500_TICKERS as stocks
''' 
-This is used to idendifty and add new features to existing training data 


'''

#import the dataset for ticker
def get_ticker_data(ticker:str):
    # Get the directory where this file is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    foldername = os.path.join(script_dir, 'training_data')
    filename = f'{ticker}_historical_data.csv'
    fullpath = os.path.join(foldername, filename)
    df = pd.read_csv(fullpath)
    df = df.drop(index=0)
    return df

# Commented out - these were running at import time
# get_ticker_data('AAPL')
# print(stocks)
