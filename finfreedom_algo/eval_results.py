"""
Live Stock Prediction and Sentiment Analysis
Uses trained ML models with real-time data from yfinance
"""

import numpy as np
import pandas as pd
import yfinance as yf
import joblib
import os
import sys
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from get_stock_data import SP500_TICKERS
from probabilistic_trading import ProbabilisticPredictor, detect_market_regime
from decision_maker import ModelDecisionMaker


def compute_RSI(df, period=14):
    """Calculate RSI indicator"""
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def compute_MACD(df):
    """Calculate MACD indicator"""
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    macd = exp1 - exp2
    signal = macd.ewm(span=9, adjust=False).mean()
    hist = macd - signal
    return macd, signal, hist


def compute_SMA(df, periods=[20, 50, 200]):
    """Calculate Simple Moving Averages"""
    smas = {}
    for period in periods:
        smas[f'SMA_{period}'] = df['Close'].rolling(window=period).mean()
    return smas


def compute_bollinger_bands(df, period=20, num_std=2):
    """Calculate Bollinger Bands"""
    sma = df['Close'].rolling(window=period).mean()
    std = df['Close'].rolling(window=period).std()
    upper = sma + (std * num_std)
    lower = sma - (std * num_std)
    return upper, sma, lower


def fetch_live_data(ticker, period='1y'):
    """
    Fetch live stock data from yfinance
    
    :param ticker: Stock ticker symbol
    :param period: Time period (1mo, 3mo, 6mo, 1y, 2y, 5y)
    :return: DataFrame with OHLCV data
    """
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        
        if df.empty:
            print(f"✗ No data returned for {ticker}")
            return None
        
        # Reset index to have Date as column
        df = df.reset_index()
        
        return df
    except Exception as e:
        print(f"✗ Error fetching data for {ticker}: {e}")
        return None


def compute_technical_features(df):
    """
    Compute all technical indicators for live data
    
    :param df: DataFrame with OHLCV data
    :return: DataFrame with technical features
    """
    df = df.copy()
    
    # RSI
    df['RSI'] = compute_RSI(df)
    
    # MACD
    df['MACD'], df['Signal'], df['MACD_Hist'] = compute_MACD(df)
    
    # SMAs
    smas = compute_SMA(df)
    for key, val in smas.items():
        df[key] = val
    
    # Bollinger Bands
    df['BB_upper'], df['BB_middle'], df['BB_lower'] = compute_bollinger_bands(df)
    
    # Price Change
    df['Price_Change'] = df['Close'].pct_change() * 100
    
    # Drop NaN rows
    df = df.dropna()
    
    return df


def create_lag_features(data, n_lags=3):
    """Create lagged features for time series"""
    df_lags = pd.DataFrame(data)
    for lag in range(1, n_lags + 1):
        for col in df_lags.columns:
            df_lags[f'{col}_lag_{lag}'] = df_lags[col].shift(lag)
    return df_lags.dropna().values


def prepare_features_for_prediction(df, n_lags=3):
    """
    Prepare features for model prediction
    
    :param df: DataFrame with technical indicators
    :param n_lags: Number of lag periods
    :return: Feature array ready for prediction
    """
    feature_cols = [
        'RSI', 'MACD', 'Signal', 'MACD_Hist',
        'SMA_20', 'SMA_50', 'SMA_200',
        'BB_upper', 'BB_middle', 'BB_lower',
        'Volume', 'Price_Change'
    ]
    
    # Get available features
    available_features = [f for f in feature_cols if f in df.columns]
    X = df[available_features].values
    
    # Normalize
    scaler = StandardScaler()
    X_normalized = scaler.fit_transform(X)
    
    # Create lag features
    X_lagged = create_lag_features(X_normalized, n_lags)
    
    # Return the last row (most recent data point)
    return X_lagged[-1:] if len(X_lagged) > 0 else None


class LiveStockPredictor:
    """Load trained models and make predictions on live data"""
    
    def __init__(self, model_dir=None, use_decision_maker=True):
        if model_dir is None:
            # Use absolute path based on this script's location
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_dir = os.path.join(script_dir, 'ML')
        self.model_dir = model_dir
        self.rf_model = None
        self.gb_model = None
        self.nn_model = None
        self.prob_predictor = ProbabilisticPredictor(model_dir)
        self.use_decision_maker = use_decision_maker
        self.decision_maker = ModelDecisionMaker(model_dir) if use_decision_maker else None
        self.load_models()
    
    def load_models(self):
        """Load pre-trained models"""
        rf_path = os.path.join(self.model_dir, 'random_forest_model.pkl')
        gb_path = os.path.join(self.model_dir, 'gradient_boost_model.pkl')
        nn_path = os.path.join(self.model_dir, 'neural_network_model.pkl')
        
        try:
            if os.path.exists(rf_path):
                self.rf_model = joblib.load(rf_path)
                print(f"✓ Loaded Random Forest model")
            else:
                print(f"⚠ Random Forest model not found at {rf_path}")
        except Exception as e:
            print(f"✗ Error loading Random Forest: {e}")
        
        try:
            if os.path.exists(gb_path):
                self.gb_model = joblib.load(gb_path)
                print(f"✓ Loaded Gradient Boosting model")
            else:
                print(f"⚠ Gradient Boosting model not found at {gb_path}")
        except Exception as e:
            print(f"✗ Error loading Gradient Boosting: {e}")
        
        try:
            if os.path.exists(nn_path):
                self.nn_model = joblib.load(nn_path)
                print(f"✓ Loaded Neural Network model")
            else:
                print(f"⚠ Neural Network model not found at {nn_path}")
        except Exception as e:
            print(f"✗ Error loading Neural Network: {e}")
    
    def predict(self, X, ticker=None, regime='TRANSITION'):
        """Make ensemble prediction with neural network and intelligent model selection"""
        if self.use_decision_maker and self.decision_maker and ticker:
            # Use decision maker for intelligent model selection
            predictions, probabilities, model_used, weights = self.decision_maker.predict_with_best_model(
                X, ticker, regime
            )
            
            # Get individual model predictions for display
            rf_pred = self.rf_model.predict(X)[0] if self.rf_model is not None else None
            rf_prob = self.rf_model.predict_proba(X)[:, 1][0] if self.rf_model is not None else None
            gb_pred = self.gb_model.predict(X)[0] if self.gb_model is not None else None
            gb_prob = self.gb_model.predict_proba(X)[:, 1][0] if self.gb_model is not None else None
            nn_pred = self.nn_model.predict(X)[0] if self.nn_model is not None else None
            nn_prob = self.nn_model.predict_proba(X)[:, 1][0] if self.nn_model is not None else None
            
            ensemble_pred = predictions[0] if hasattr(predictions, '__iter__') else predictions
            ensemble_prob = probabilities[0] if hasattr(probabilities, '__iter__') else probabilities
            
            return (rf_pred, rf_prob, gb_pred, gb_prob, nn_pred, nn_prob,
                    ensemble_pred, ensemble_prob, model_used, weights)
        
        # Standard ensemble without decision maker
        if self.rf_model is None or self.gb_model is None:
            return None, None, None, None, None, None, None, None, None, None
        
        # Random Forest prediction
        rf_prob = self.rf_model.predict_proba(X)[:, 1]
        rf_pred = self.rf_model.predict(X)
        
        # Gradient Boosting prediction
        gb_prob = self.gb_model.predict_proba(X)[:, 1]
        gb_pred = self.gb_model.predict(X)
        
        # Neural Network prediction (sentiment)
        nn_prob = None
        nn_pred = None
        if self.nn_model is not None:
            nn_prob = self.nn_model.predict_proba(X)[:, 1]
            nn_pred = self.nn_model.predict(X)
        
        # Ensemble (average probabilities including neural network)
        if nn_prob is not None:
            ensemble_prob = (rf_prob + gb_prob + nn_prob) / 3
        else:
            ensemble_prob = (rf_prob + gb_prob) / 2
        ensemble_pred = (ensemble_prob > 0.5).astype(int)
        
        return (rf_pred[0], rf_prob[0], gb_pred[0], gb_prob[0], 
                nn_pred[0] if nn_pred is not None else None, 
                nn_prob[0] if nn_prob is not None else None,
                ensemble_pred[0], ensemble_prob[0],
                'ensemble', None)
    
    def get_sentiment(self, probability, regime='TRANSITION'):
        """Convert probability to sentiment using probabilistic trading thresholds"""
        signal, confidence = self.prob_predictor.regime_adjusted_signal(probability, regime)
        
        # Map signal to sentiment string
        sentiment_map = {
            'STRONG_BUY': 'STRONG BUY',
            'BUY': 'BUY',
            'HOLD': 'HOLD',
            'NEUTRAL': 'NEUTRAL',
            'SELL': 'SELL',
            'STRONG_SELL': 'STRONG SELL'
        }
        
        return sentiment_map.get(signal, 'HOLD')
    
    def analyze_ticker(self, ticker, period='1y'):
        """
        Fetch live data and make prediction
        
        :param ticker: Stock ticker symbol
        :param period: Historical period to fetch
        :return: Prediction results dictionary
        """
        print(f"\n{'='*70}")
        print(f"Analyzing {ticker} with Live Data from yfinance")
        print(f"{'='*70}")
        
        # Fetch live data
        print(f"[1/4] Fetching live data for {ticker}...")
        df = fetch_live_data(ticker, period)
        if df is None:
            return None
        print(f"✓ Fetched {len(df)} days of data")
        
        # Compute technical features
        print(f"[2/4] Computing technical indicators...")
        df = compute_technical_features(df)
        print(f"✓ Computed features: RSI, MACD, SMA, Bollinger Bands")
        
        # Prepare features
        print(f"[3/4] Preparing features for prediction...")
        X = prepare_features_for_prediction(df)
        if X is None:
            print("✗ Failed to prepare features")
            return None
        print(f"✓ Feature shape: {X.shape}")
        
        # Make prediction
        print(f"[4/4] Making prediction...")
        
        # Detect market regime for sentiment adjustment
        regime = detect_market_regime(df).iloc[-1]
        
        (rf_pred, rf_prob, gb_pred, gb_prob, 
         nn_pred, nn_prob, ensemble_pred, ensemble_prob,
         model_used, weights) = self.predict(X, ticker, regime)
        
        if ensemble_pred is None:
            print("✗ Prediction failed")
            return None
        
        # Display model selection info
        if self.use_decision_maker and model_used:
            print(f"✓ Selected Model: {model_used.upper()}")
            if weights:
                weight_str = ", ".join([f"{k.upper()}={v*100:.1f}%" for k, v in weights.items()])
                print(f"  Weights: {weight_str}")
        
        # Get current price and stats
        current_price = float(df['Close'].iloc[-1])
        price_change_1d = float(df['Price_Change'].iloc[-1])
        rsi = float(df['RSI'].iloc[-1])
        
        result = {
            'ticker': ticker,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'current_price': current_price,
            'price_change_1d': price_change_1d,
            'rsi': rsi,
            'market_regime': regime,
            'rf_prediction': int(rf_pred) if rf_pred is not None else None,
            'rf_probability': float(rf_prob) if rf_prob is not None else None,
            'gb_prediction': int(gb_pred) if gb_pred is not None else None,
            'gb_probability': float(gb_prob) if gb_prob is not None else None,
            'nn_prediction': int(nn_pred) if nn_pred is not None else None,
            'nn_probability': float(nn_prob) if nn_prob is not None else None,
            'ensemble_prediction': int(ensemble_pred),
            'ensemble_probability': float(ensemble_prob),
            'model_used': model_used if model_used else 'ensemble',
            'sentiment': self.get_sentiment(ensemble_prob, regime)
        }
        
        self.print_result(result)
        return result
    
    def print_result(self, result):
        """Pretty print prediction result"""
        print(f"\n{'-'*70}")
        print(f"PREDICTION RESULTS")
        print(f"{'-'*70}")
        print(f"Stock:           {result['ticker']}")
        print(f"Timestamp:       {result['timestamp']}")
        print(f"Current Price:   ${result['current_price']:.2f}")
        print(f"24h Change:      {result['price_change_1d']:.2f}%")
        print(f"RSI:             {result['rsi']:.2f}")
        print(f"Market Regime:   {result['market_regime']}")
        print(f"\nModel Predictions (1=UP >=1% in 5 days, 0=DOWN):")
        print(f"  Random Forest:      {result['rf_prediction']} (confidence: {result['rf_probability']*100:.1f}%)")
        print(f"  Gradient Boosting:  {result['gb_prediction']} (confidence: {result['gb_probability']*100:.1f}%)")
        if result.get('nn_prediction') is not None:
            print(f"  Neural Network:     {result['nn_prediction']} (confidence: {result['nn_probability']*100:.1f}%)")
        print(f"  Ensemble:           {result['ensemble_prediction']} (confidence: {result['ensemble_probability']*100:.1f}%)")
        print(f"\n{'-'*70}")
        print(f"SELECTED MODEL: {result.get('model_used', 'ensemble').upper()}")
        print(f"SENTIMENT: {result['sentiment']} (Regime-Adjusted)")
        print(f"{'-'*70}\n")
    
    def analyze_portfolio(self, tickers):
        """Analyze multiple stocks"""
        results = []
        
        print(f"\n{'='*70}")
        print(f"PORTFOLIO ANALYSIS - {len(tickers)} Stocks")
        print(f"{'='*70}\n")
        
        for ticker in tickers:
            result = self.analyze_ticker(ticker)
            if result:
                results.append(result)
        
        self.print_portfolio_summary(results)
        return results
    
    def print_portfolio_summary(self, results):
        """Print summary of portfolio predictions"""
        if not results:
            print("\n✗ No predictions available")
            return
        
        print(f"\n{'='*70}")
        print("PORTFOLIO SUMMARY")
        print(f"{'='*70}\n")
        
        # Sort by ensemble probability (highest first)
        results_sorted = sorted(results, key=lambda x: x['ensemble_probability'], reverse=True)
        
        # Separate by prediction
        bullish = [r for r in results_sorted if r['ensemble_prediction'] == 1]
        bearish = [r for r in results_sorted if r['ensemble_prediction'] == 0]
        
        print(f"BULLISH SIGNALS (Predicted to GO UP >=1%):")
        if bullish:
            for r in bullish:
                regime_label = f"[{r.get('market_regime', 'N/A')}]"
                print(f"  {r['ticker']:6s} {regime_label:12s} | ${r['current_price']:8.2f} | "
                      f"Confidence: {r['ensemble_probability']*100:5.1f}% | {r['sentiment']}")
        else:
            print("  (None)")
        
        print(f"\nBEARISH SIGNALS (Predicted to stay flat or go DOWN):")
        if bearish:
            for r in bearish:
                regime_label = f"[{r.get('market_regime', 'N/A')}]"
                print(f"  {r['ticker']:6s} {regime_label:12s} | ${r['current_price']:8.2f} | "
                      f"Confidence: {(1-r['ensemble_probability'])*100:5.1f}% | {r['sentiment']}")
        else:
            print("  (None)")
        
        print(f"\nTotal: {len(bullish)} BUY signals | {len(bearish)} SELL/HOLD signals")
        print(f"{'='*70}\n")

#this function call is for TESITNG ONLY
def main():
    """Main execution function"""
    # Initialize predictor
    predictor = LiveStockPredictor()
    
    # Test with a few tickers
    test_tickers = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA']
    
    print("\n" + "="*70)
    print("LIVE STOCK PREDICTION SYSTEM")
    print("Using trained ML models with real-time yfinance data")
    print("="*70)
    
    # Analyze portfolio
    results = predictor.analyze_portfolio(test_tickers)
    
    # Save results to CSV
    if results:
        df_results = pd.DataFrame(results)
        output_file = 'live_predictions.csv'
        df_results.to_csv(output_file, index=False)
        print(f"✓ Results saved to {output_file}")


if __name__ == "__main__":
    main()
