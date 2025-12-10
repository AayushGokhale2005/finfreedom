"""Data loading and cleaning utilities for stock datasets."""

import os
import pandas as pd
import numpy as np

# Columns we expect in the dataset (order matters for modeling)
REQUIRED_NUMERIC_COLS = [
    'Close', 'High', 'Low', 'Open', 'Volume',
    'RSI', 'MACD', 'Signal', 'MACD_Hist',
    'SMA_20', 'SMA_50', 'SMA_200',
    'BB_upper', 'BB_middle', 'BB_lower',
    'Price_Change',
]


def load_and_clean_dataset(ticker: str, data_path: str = None) -> pd.DataFrame:
    """
    Load a ticker CSV, ensure required numeric columns exist (adding NaNs if missing),
    convert to numeric, drop NA rows, and return a clean DataFrame.
    """
    if data_path is None:
        # Use absolute path based on this script's location
        script_dir = os.path.dirname(os.path.abspath(__file__))
        data_path = os.path.join(script_dir, 'training_data')
    
    filepath = os.path.join(data_path, f"{ticker}_historical_data.csv")
    df = pd.read_csv(filepath)

    # Remove possible header rows that repeat column names
    df = df[df['Close'] != 'Close'].copy()
    df = df.reset_index(drop=True)

    # Add missing required columns as NaN
    for col in REQUIRED_NUMERIC_COLS:
        if col not in df.columns:
            df[col] = np.nan

    # Convert required columns to numeric
    for col in REQUIRED_NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Drop rows with NA in any required column
    df = df.dropna(subset=REQUIRED_NUMERIC_COLS)
    return df[REQUIRED_NUMERIC_COLS + [c for c in df.columns if c not in REQUIRED_NUMERIC_COLS]]
