"""
ML-Powered Stock Recommendation Service
Integrates recommendation_system.py with technical indicators and ML models
"""

import pandas as pd
import numpy as np
import os
from typing import Dict, List, Optional

# Calculate path to finfreedom_algo training data
_this_file_dir = os.path.dirname(os.path.abspath(__file__))  # /backend/app/services
_backend_dir = os.path.dirname(os.path.dirname(_this_file_dir))  # /backend
_project_root = os.path.dirname(_backend_dir)  # /Projects/FinFreedom
FINFREEDOM_ALGO_PATH = os.path.join(_project_root, 'finfreedom_algo')


class MLRecommendationService:
    """
    ML-Powered Stock Recommendation Service
    Analyzes technical indicators and provides buy/sell/hold recommendations
    """
    
    def __init__(self, data_path: str = None):
        """
        Initialize the recommendation service
        
        Args:
            data_path: Path to training_data folder (default: finfreedom_algo/training_data)
        """
        self.recommendation_scores = {
            'BUY': 3,
            'HOLD': 2,
            'SELL': 1
        }
        
        # Add simple caching dictionary
        self._recommendation_cache = {}
        
        if data_path is None:
            self.data_path = os.path.join(FINFREEDOM_ALGO_PATH, 'training_data')
        else:
            self.data_path = data_path
    
    def get_latest_data(self, ticker: str) -> Optional[pd.Series]:
        """
        Get the latest row of data for a ticker - LIVE from Yahoo Finance with CSV fallback
        
        Args:
            ticker: Ticker symbol
            
        Returns:
            Latest row as Series or None if error
        """
        try:
            # Try to fetch live data from Yahoo Finance first
            import sys
            live_data_path = os.path.join(FINFREEDOM_ALGO_PATH)
            if live_data_path not in sys.path:
                sys.path.insert(0, live_data_path)
            
            from live_data_service import LiveDataService
            
            live_service = LiveDataService()
            live_data = live_service.get_live_price_and_data(ticker)
            
            if live_data is not None:
                # Convert live data dict to pandas Series for compatibility
                return pd.Series(live_data)
            else:
                # Fallback to CSV if live data fails
                print(f"⚠ Could not fetch live data for {ticker}, using CSV fallback")
                return self._get_csv_data(ticker)
                
        except Exception as e:
            print(f"✗ Error in get_latest_data for {ticker}: {str(e)}")
            # Fallback to CSV on error
            return self._get_csv_data(ticker)
    
    def _get_csv_data(self, ticker: str) -> Optional[pd.Series]:
        """
        Fallback method to get data from CSV file
        
        Args:
            ticker: Ticker symbol
            
        Returns:
            Latest row as Series or None if error
        """
        try:
            filename = f'{ticker}_historical_data.csv'
            fullpath = os.path.join(self.data_path, filename)
            
            if not os.path.exists(fullpath):
                print(f"Data file not found: {fullpath}")
                return None
            
            df = pd.read_csv(fullpath)
            # Clean up data rows
            df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
            df = df.dropna(subset=['Close'])
            
            if len(df) == 0:
                return None
            
            return df.iloc[-1]  # Return latest row
        except Exception as e:
            print(f"Error loading CSV data for {ticker}: {str(e)}")
            return None
    
    def analyze_rsi(self, rsi_value: float) -> tuple:
        """
        Analyze RSI for buy/sell signals
        
        Args:
            rsi_value: RSI value (0-100)
            
        Returns:
            Tuple of (signal, strength)
        """
        if pd.isna(rsi_value):
            return 'HOLD', 0.0
        
        if rsi_value <= 30:
            return 'BUY', abs(30 - rsi_value) / 30
        elif rsi_value >= 70:
            return 'SELL', abs(rsi_value - 70) / 30
        else:
            return 'HOLD', 0.5
    
    def analyze_macd(self, row: pd.Series) -> tuple:
        """
        Analyze MACD for buy/sell signals
        
        Args:
            row: Data row with MACD, Signal
            
        Returns:
            Tuple of (signal, strength)
        """
        macd = row.get('MACD', np.nan)
        signal = row.get('Signal', np.nan)
        
        if pd.isna(macd) or pd.isna(signal):
            return 'HOLD', 0.0
        
        if macd > signal:
            strength = min(abs(macd - signal) / abs(signal) if signal != 0 else 0, 1.0)
            return 'BUY', strength
        elif macd < signal:
            strength = min(abs(macd - signal) / abs(signal) if signal != 0 else 0, 1.0)
            return 'SELL', strength
        else:
            return 'HOLD', 0.5
    
    def analyze_bollinger_bands(self, row: pd.Series) -> tuple:
        """
        Analyze Bollinger Bands for buy/sell signals
        
        Args:
            row: Data row with Close, BB_upper, BB_lower
            
        Returns:
            Tuple of (signal, strength)
        """
        close = row.get('Close', np.nan)
        bb_upper = row.get('BB_upper', np.nan)
        bb_lower = row.get('BB_lower', np.nan)
        
        if pd.isna(close) or pd.isna(bb_upper) or pd.isna(bb_lower):
            return 'HOLD', 0.5
        
        close = float(close)
        bb_upper = float(bb_upper)
        bb_lower = float(bb_lower)
        
        # Price near lower band - potential buy
        if close <= bb_lower * 1.02:
            strength = (bb_lower - close) / (bb_upper - bb_lower) if (bb_upper - bb_lower) != 0 else 0
            return 'BUY', min(strength + 0.3, 1.0)
        # Price near upper band - potential sell
        elif close >= bb_upper * 0.98:
            strength = (close - bb_upper) / (bb_upper - bb_lower) if (bb_upper - bb_lower) != 0 else 0
            return 'SELL', min(strength + 0.3, 1.0)
        else:
            return 'HOLD', 0.5
    
    def analyze_moving_averages(self, row: pd.Series) -> tuple:
        """
        Analyze SMA for trend signals
        
        Args:
            row: Data row with Close, SMA_20, SMA_50
            
        Returns:
            Tuple of (signal, strength)
        """
        close = row.get('Close', np.nan)
        sma_20 = row.get('SMA_20', np.nan)
        sma_50 = row.get('SMA_50', np.nan)
        
        if pd.isna(close) or pd.isna(sma_20) or pd.isna(sma_50):
            return 'HOLD', 0.5
        
        close = float(close)
        sma_20 = float(sma_20)
        sma_50 = float(sma_50)
        
        # Uptrend signals
        if close > sma_20 > sma_50:
            strength = (close - sma_50) / sma_50 if sma_50 != 0 else 0
            return 'BUY', min(strength + 0.2, 1.0)
        # Downtrend signals
        elif close < sma_20 < sma_50:
            strength = (sma_50 - close) / sma_50 if sma_50 != 0 else 0
            return 'SELL', min(strength + 0.2, 1.0)
        else:
            return 'HOLD', 0.5
    
    def generate_recommendation(self, ticker: str) -> Dict:
        """
        Generate a buy/sell/hold recommendation for a ticker
        
        Args:
            ticker: Ticker symbol
            
        Returns:
            Dictionary with recommendation and analysis
        """
        # Check cache first
        if ticker in self._recommendation_cache:
            return self._recommendation_cache[ticker]
        
        # Get latest data
        latest_data = self.get_latest_data(ticker)
        if latest_data is None:
            return {
                'ticker': ticker,
                'recommendation': 'HOLD',
                'confidence': 0.0,
                'signal_breakdown': {},
                'price': 0.0,
                'price_change_pct': 0.0,
                'error': 'Unable to fetch data'
        }
        
        # Analyze each indicator
        rsi_signal, rsi_strength = self.analyze_rsi(latest_data.get('RSI', np.nan))
        macd_signal, macd_strength = self.analyze_macd(latest_data)
        bb_signal, bb_strength = self.analyze_bollinger_bands(latest_data)
        sma_signal, sma_strength = self.analyze_moving_averages(latest_data)
        
        # Combine signals with weighted approach
        signals = [
            (rsi_signal, rsi_strength, 0.25),
            (macd_signal, macd_strength, 0.25),
            (bb_signal, bb_strength, 0.25),
            (sma_signal, sma_strength, 0.25),
        ]
        
        # Calculate weighted score
        buy_score = sum(strength * weight for signal, strength, weight in signals if signal == 'BUY')
        sell_score = sum(strength * weight for signal, strength, weight in signals if signal == 'SELL')
        
        # Determine final recommendation
        if buy_score > sell_score and buy_score > 0.4:
            final_recommendation = 'BUY'
            # Confidence: how much stronger BUY is than SELL
            confidence = round(abs(buy_score - sell_score) / (buy_score + sell_score + 1e-6), 3)
        elif sell_score > buy_score and sell_score > 0.4:
            final_recommendation = 'SELL'
            # Confidence: how much stronger SELL is than BUY
            confidence = round(abs(sell_score - buy_score) / (sell_score + buy_score + 1e-6), 3)
        else:
            final_recommendation = 'HOLD'
            # Confidence: lower if BUY/SELL are strong, higher if both are weak
            hold_confidence = 1 - max(buy_score, sell_score)
            confidence = round(max(hold_confidence, 0.3), 3)  # Ensure minimum 30% confidence for HOLD
        
        result = {
            'ticker': ticker,
            'recommendation': final_recommendation,
            'confidence': round(confidence, 3),
            'signal_breakdown': {
                'RSI': {
                    'signal': rsi_signal,
                    'value': round(float(latest_data.get('RSI', 0)), 2)
                },
                'MACD': {
                    'signal': macd_signal,
                    'value': round(float(latest_data.get('MACD', 0)), 4)
                },
                'Bollinger_Bands': {
                    'signal': bb_signal
                },
                'Moving_Averages': {
                    'signal': sma_signal
                },
            },
            'price': round(float(latest_data.get('Close', 0)), 2),
            'price_change_pct': round(float(latest_data.get('Price_Change', 0)), 2)
        }
        # Cache the result
        self._recommendation_cache[ticker] = result
        return result
    
    def recommend_multiple(self, tickers: List[str], limit: int = 10) -> List[Dict]:
        """
        Generate recommendations for multiple tickers
        
        Args:
            tickers: List of ticker symbols
            limit: Maximum number of recommendations to return
            
        Returns:
            List of recommendations sorted by confidence (BUY first)
        """
        recommendations = []
        print(f"Analyzing {len(tickers)} tickers for recommendations...")
        
        for ticker in tickers:
            try:
                rec = self.generate_recommendation(ticker)
                recommendations.append(rec)
                print(f"  ✓ {ticker}: {rec['recommendation']} (confidence: {rec['confidence']})")
            except Exception as e:
                print(f"  ✗ {ticker}: Error - {str(e)}")
        
        # Sort by recommendation priority and confidence
        rec_priority = {'BUY': 0, 'HOLD': 1, 'SELL': 2}
        recommendations.sort(
            key=lambda x: (rec_priority[x['recommendation']], -x['confidence'])
        )
        
        return recommendations[:limit]
    
    def get_top_buy_recommendations(self, tickers: List[str], limit: int = 5) -> List[Dict]:
        """
        Get top BUY recommendations from a list of tickers
        
        Args:
            tickers: List of ticker symbols
            limit: Number of recommendations to return
            
        Returns:
            List of top BUY recommendations
        """
        all_recommendations = self.recommend_multiple(tickers, limit=len(tickers))
        
        # Filter only BUY recommendations
        buy_recommendations = [rec for rec in all_recommendations if rec['recommendation'] == 'BUY']
        
        # Sort by confidence
        buy_recommendations.sort(key=lambda x: x['confidence'], reverse=True)
        
        return buy_recommendations[:limit]
    
    def get_top_recommendations(self, tickers: List[str], limit: int = 5) -> List[Dict]:
        """
        Get top recommendations from a list of tickers, sorted by confidence
        Returns recommendations regardless of signal type (BUY, HOLD, SELL)
        
        Args:
            tickers: List of ticker symbols
            limit: Number of recommendations to return
            
        Returns:
            List of top recommendations sorted by confidence
        """
        all_recommendations = self.recommend_multiple(tickers, limit=len(tickers))
        
        # Sort by recommendation type priority and confidence
        rec_priority = {'BUY': 0, 'HOLD': 1, 'SELL': 2}
        all_recommendations.sort(
            key=lambda x: (rec_priority[x['recommendation']], -x['confidence'])
        )
        
        return all_recommendations[:limit]
