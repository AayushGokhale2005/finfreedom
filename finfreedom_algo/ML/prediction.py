"""
Model Prediction and Inference System - Scikit-Learn Version
Load trained models and make predictions on new data
"""

import numpy as np
import pandas as pd
import os
import joblib
from sklearn.preprocessing import StandardScaler


class ModelPredictor:
    """Load and use trained models for predictions"""
    
    def __init__(self, model_dir: str = None, lookback_period: int = 60):
        if model_dir is None:
            # Use absolute path based on this script's location
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_dir = script_dir
        self.model_dir = model_dir
        self.lookback_period = lookback_period
        self.rf_model = None
        self.gb_model = None
        self.scaler = StandardScaler()
        self.load_models()
    
    def load_models(self):
        """Load pre-trained models"""
        rf_path = os.path.join(self.model_dir, 'random_forest_model.pkl')
        gb_path = os.path.join(self.model_dir, 'gradient_boost_model.pkl')
        
        try:
            if os.path.exists(rf_path):
                self.rf_model = joblib.load(rf_path)
                print(f"✓ Loaded Random Forest model from {rf_path}")
            else:
                print(f"⚠ Random Forest model not found at {rf_path}")
        except Exception as e:
            print(f"✗ Error loading Random Forest model: {e}")
        
        try:
            if os.path.exists(gb_path):
                self.gb_model = joblib.load(gb_path)
                print(f"✓ Loaded Gradient Boosting model from {gb_path}")
            else:
                print(f"⚠ Gradient Boosting model not found at {gb_path}")
        except Exception as e:
            print(f"✗ Error loading Gradient Boosting model: {e}")
    
    def predict_rf(self, X: np.ndarray):
        """Make predictions using Random Forest model"""
        if self.rf_model is None:
            return None, None
        
        y_prob = self.rf_model.predict_proba(X)[:, 1]
        y_pred = self.rf_model.predict(X)
        
        return y_pred, y_prob
    
    def predict_gb(self, X: np.ndarray):
        """Make predictions using Gradient Boosting model"""
        if self.gb_model is None:
            return None, None
        
        y_prob = self.gb_model.predict_proba(X)[:, 1]
        y_pred = self.gb_model.predict(X)
        
        return y_pred, y_prob
    
    def ensemble_predict(self, X: np.ndarray, weights: list = None):
        """Combine predictions from both models using weighted ensemble"""
        if weights is None:
            weights = [0.5, 0.5]  # Equal weight
        
        rf_pred, rf_prob = self.predict_rf(X)
        gb_pred, gb_prob = self.predict_gb(X)
        
        if rf_prob is None or gb_prob is None:
            return None, None
        
        # Ensemble probability
        ensemble_prob = (rf_prob * weights[0] + gb_prob * weights[1]) / sum(weights)
        ensemble_pred = (ensemble_prob > 0.5).astype(int)
        
        return ensemble_pred, ensemble_prob


class RealTimePrediction:
    """Make real-time predictions on latest stock data"""
    
    def __init__(self, model_dir: str = 'ML', lookback_period: int = 60):
        self.predictor = ModelPredictor(model_dir, lookback_period)
        self.lookback_period = lookback_period
        self.scaler = StandardScaler()
    
    def create_lag_features(self, data: np.ndarray, n_lags: int = 3):
        """Create lag features for prediction"""
        df_lags = pd.DataFrame(data)
        for lag in range(1, n_lags + 1):
            for col in df_lags.columns:
                df_lags[f'{col}_lag_{lag}'] = df_lags[col].shift(lag)
        
        return df_lags.dropna().values
    
    def prepare_features(self, df: pd.DataFrame, features: list = None):
        """Prepare features for prediction"""
        if features is None:
            features = ['RSI', 'MACD', 'Signal', 'MACD_Hist', 'SMA_20', 'SMA_50', 
                       'SMA_200', 'BB_upper', 'BB_middle', 'BB_lower', 'Volume', 'Price_Change']
        
        available_features = [f for f in features if f in df.columns]
        data = df[available_features].values[-1:]  # Latest row
        
        # Normalize
        data_normalized = self.scaler.fit_transform(data)
        
        # Create lag features
        X = self.create_lag_features(data_normalized, n_lags=3)
        
        return X
    
    def predict_ticker(self, ticker: str, data_path: str = 'training_data'):
        """Predict trend for a ticker"""
        try:
            # Load data
            filepath = os.path.join(data_path, f'{ticker}_historical_data.csv')
            df = pd.read_csv(filepath)
            
            # Clean
            df = df[df['Close'] != 'Close'].copy()
            df = df.reset_index(drop=True)
            
            numeric_cols = ['Close', 'High', 'Low', 'Open', 'Volume', 'RSI', 'SMA_20', 
                          'SMA_50', 'SMA_200', 'MACD', 'Signal', 'MACD_Hist',
                          'BB_upper', 'BB_middle', 'BB_lower', 'Price_Change']
            
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            df = df.dropna()
            
            if len(df) < 20:
                print(f"✗ Insufficient data for {ticker}")
                return None
            
            # Prepare features
            X = self.prepare_features(df)
            
            # Make predictions
            rf_pred, rf_prob = self.predictor.predict_rf(X)
            gb_pred, gb_prob = self.predictor.predict_gb(X)
            ensemble_pred, ensemble_prob = self.predictor.ensemble_predict(X)
            
            current_price = float(df['Close'].iloc[-1])
            price_change = float(df['Price_Change'].iloc[-1]) if 'Price_Change' in df.columns else 0.0
            
            return {
                'ticker': ticker,
                'current_price': current_price,
                'price_change_pct': price_change,
                'rf_prediction': int(rf_pred[0]) if rf_pred is not None else None,
                'rf_probability': float(rf_prob[0]) if rf_prob is not None else None,
                'gb_prediction': int(gb_pred[0]) if gb_pred is not None else None,
                'gb_probability': float(gb_prob[0]) if gb_prob is not None else None,
                'ensemble_prediction': int(ensemble_pred[0]) if ensemble_pred is not None else None,
                'ensemble_probability': float(ensemble_prob[0]) if ensemble_prob is not None else None,
            }
        
        except Exception as e:
            print(f"✗ Error predicting {ticker}: {e}")
            return None
    
    def predict_portfolio(self, tickers: list):
        """Predict trends for multiple tickers"""
        predictions = []
        print(f"Making predictions for {len(tickers)} tickers...\n")
        
        for ticker in tickers:
            pred = self.predict_ticker(ticker)
            if pred is not None:
                predictions.append(pred)
                self.print_prediction(pred)
        
        return predictions
    
    def print_prediction(self, pred: dict):
        """Pretty print prediction"""
        print(f"{'='*70}")
        print(f"Stock: {pred['ticker']}")
        print(f"Current Price: ${pred['current_price']:.2f}")
        print(f"Price Change: {pred['price_change_pct']:.2f}%")
        print(f"\nModel Predictions (1=Price UP, 0=Price DOWN):")
        print(f"  Random Forest:     {pred['rf_prediction']} (confidence: {pred['rf_probability']*100:.1f}%)" 
              if pred['rf_prediction'] is not None else "  Random Forest:     Not available")
        print(f"  Gradient Boosting: {pred['gb_prediction']} (confidence: {pred['gb_probability']*100:.1f}%)"
              if pred['gb_prediction'] is not None else "  Gradient Boosting: Not available")
        print(f"  Ensemble:          {pred['ensemble_prediction']} (confidence: {pred['ensemble_probability']*100:.1f}%)"
              if pred['ensemble_prediction'] is not None else "  Ensemble:          Not available")
        print(f"{'='*70}\n")

'''
Test Usecase


'''
if __name__ == "__main__":
    from get_stock_data import SP500_TICKERS
    
    # Initialize predictor
    predictor = RealTimePrediction()
    
    # Make predictions for a few tickers
    test_tickers = ['AAPL', 'MSFT', 'GOOGL']
    predictions = predictor.predict_portfolio(test_tickers)
    
    # Generate summary
    if predictions:
        print("\n" + "="*70)
        print("PREDICTION SUMMARY - Stocks Predicted to GO UP")
        print("="*70)
        bullish = [p for p in predictions if p['ensemble_prediction'] == 1]
        for pred in bullish:
            print(f"{pred['ticker']}: {pred['ensemble_probability']*100:.1f}% confidence")
