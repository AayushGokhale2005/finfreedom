import yfinance as yf
import csv
import numpy as np
import pandas as pd
import os
from feature_exrtraction import get_ticker_data 
from get_stock_data import SP500_TICKERS
def compute_RSI(data:pd.DataFrame, ticker:str):
    '''
    Compute Relative Strength Index (RSI) for stock data
    
    :param data: stock data
    :type data: pd.DataFrame
    :param ticker: Ticker Name
    :type ticker: str

    Conditions of RSI:
    - Asset considered overbought : RSI >= 70
    - Asset considered oversold   : RSI <= 30
    - Neutral                     : RSI around 50
    '''
    period = 14

    df = data.copy()
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df = df.dropna(subset=['Close'])

    deltas = df['Close'].diff()
    gains = deltas.clip(lower=0)
    losses = -deltas.clip(upper=0)

    avg_gain = gains.rolling(window=period, min_periods=period).mean()
    avg_loss = losses.rolling(window=period, min_periods=period).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.where(avg_loss != 0, 100)

    df['RSI'] = rsi
    return df


def compute_SMA(data:pd.DataFrame, ticker:str, periods=[20, 50, 200]):
    '''
    Compute Simple Moving Averages (SMA)
    
    :param data: stock data
    :type data: pd.DataFrame
    :param ticker: Ticker Name
    :type ticker: str
    :param periods: SMA periods to calculate
    :type periods: list
    
    Returns DataFrame with SMA columns added
    '''
    df = data.copy()
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    
    for period in periods:
        df[f'SMA_{period}'] = df['Close'].rolling(window=period).mean()
    
    return df


def compute_MACD(data:pd.DataFrame, ticker:str):
    '''
    Compute MACD (Moving Average Convergence Divergence)
    
    :param data: stock data
    :type data: pd.DataFrame
    :param ticker: Ticker Name
    :type ticker: str
    
    Returns DataFrame with MACD, Signal, and Histogram
    '''
    df = data.copy()
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    
    df['MACD'] = exp1 - exp2
    df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
    df['MACD_Hist'] = df['MACD'] - df['Signal']
    
    return df


def compute_bollinger_bands(data:pd.DataFrame, ticker:str, period=20, num_std=2):
    '''
    Compute Bollinger Bands
    
    :param data: stock data
    :type data: pd.DataFrame
    :param ticker: Ticker Name
    :type ticker: str
    :param period: Period for moving average
    :type period: int
    :param num_std: Number of standard deviations
    :type num_std: int
    
    Returns DataFrame with BB_upper, BB_middle, BB_lower
    '''
    df = data.copy()
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    
    df['BB_middle'] = df['Close'].rolling(window=period).mean()
    bb_std = df['Close'].rolling(window=period).std()
    
    df['BB_upper'] = df['BB_middle'] + (num_std * bb_std)
    df['BB_lower'] = df['BB_middle'] - (num_std * bb_std)
    
    return df


def calculate_all_features(data:pd.DataFrame, ticker:str):
    '''
    Calculate all technical features for a stock
    
    :param data: stock data
    :type data: pd.DataFrame
    :param ticker: Ticker Name
    :type ticker: str
    
    Returns DataFrame with all computed features
    '''
    df = data.copy()
    
    # Compute each feature
    df = compute_RSI(df, ticker)
    df = compute_SMA(df, ticker)
    df = compute_MACD(df, ticker)
    df = compute_bollinger_bands(df, ticker)
    
    # Compute price change percentage
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df['Price_Change'] = df['Close'].pct_change() * 100
    
    return df


def save_features_to_csv(ticker:str):
    '''
    Load ticker data, compute features, and save back to CSV
    
    :param ticker: Ticker symbol
    :type ticker: str
    '''
    try:
        data = get_ticker_data(ticker)
        
        featured_data = calculate_all_features(data, ticker)
        
        # Use absolute path based on this script's location
        script_dir = os.path.dirname(os.path.abspath(__file__))
        foldername = os.path.join(script_dir, 'training_data')
        filename = f'{ticker}_historical_data.csv'
        fullpath = os.path.join(foldername, filename)
        
        featured_data.to_csv(fullpath, index=False)
        print(f" Features calculated and saved for {ticker}")
        
        return featured_data
        
    except Exception as e:
        print(f"Error processing {ticker}: {str(e)}")
        return None


def process_all_tickers(tickers:list):
    '''
    Process all tickers and add features to their CSV files
    
    :param tickers: List of ticker symbols
    :type tickers: list
    '''
    print(f"Processing {len(tickers)} tickers...")
    for ticker in tickers:
        save_features_to_csv(ticker)
    print(" All tickers processed!")

# Commented out - don't run at import time
# process_all_tickers(SP500_TICKERS)

if __name__ == "__main__":
    # Only run when script is executed directly
    process_all_tickers(SP500_TICKERS)