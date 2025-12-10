import pandas as pd
import numpy as np
import os
from stock_feature_calculation import save_features_to_csv
from feature_exrtraction import get_ticker_data


class StockRecommendationSystem:
    '''
    Stock Recommendation System that analyzes technical indicators
    and provides buy/sell/hold recommendations
    '''
    
    def __init__(self):
        self.recommendation_scores = {
            'BUY': 3,
            'HOLD': 2,
            'SELL': 1
        }
    
    def get_latest_data(self, ticker: str):
        '''
        Get the latest row of data for a ticker - LIVE from Yahoo Finance with CSV fallback
        
        :param ticker: Ticker symbol
        :type ticker: str
        :return: Latest row as Series or None if error
        '''
        try:
            # Try to fetch live data from Yahoo Finance first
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
    
    def _get_csv_data(self, ticker: str):
        '''
        Fallback method to get data from CSV file
        
        :param ticker: Ticker symbol
        :type ticker: str
        :return: Latest row as Series or None if error
        '''
        try:
            # Use absolute path based on this script's location
            script_dir = os.path.dirname(os.path.abspath(__file__))
            foldername = os.path.join(script_dir, 'training_data')
            filename = f'{ticker}_historical_data.csv'
            fullpath = os.path.join(foldername, filename)
            
            df = pd.read_csv(fullpath)
            # Clean up data rows (skip header rows if any)
            df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
            df = df.dropna(subset=['Close'])
            
            if len(df) == 0:
                return None
            
            return df.iloc[-1]  # Return latest row
        except Exception as e:
            print(f"✗ Error loading CSV data for {ticker}: {str(e)}")
            return None
    
    def analyze_rsi(self, rsi_value: float):
        '''
        Analyze RSI for buy/sell signals
        
        :param rsi_value: RSI value (0-100)
        :type rsi_value: float
        :return: ('BUY', 'HOLD', 'SELL', strength)
        '''
        if pd.isna(rsi_value):
            return 'HOLD', 0.0
        
        if rsi_value <= 30:
            return 'BUY', abs(30 - rsi_value) / 30  # Strength 0-1
        elif rsi_value >= 70:
            return 'SELL', abs(rsi_value - 70) / 30
        else:
            return 'HOLD', 0.5
    
    def analyze_macd(self, row: pd.Series):
        '''
        Analyze MACD for buy/sell signals
        
        :param row: Data row with MACD, Signal, MACD_Hist
        :type row: pd.Series
        :return: ('BUY', 'HOLD', 'SELL')
        '''
        macd = row.get('MACD', np.nan)
        signal = row.get('Signal', np.nan)
        
        if pd.isna(macd) or pd.isna(signal):
            return 'HOLD', 0.0
        
        if macd > signal:
            return 'BUY', min(abs(macd - signal) / abs(signal) if signal != 0 else 0, 1.0)
        elif macd < signal:
            return 'SELL', min(abs(macd - signal) / abs(signal) if signal != 0 else 0, 1.0)
        else:
            return 'HOLD', 0.5
    
    def analyze_bollinger_bands(self, row: pd.Series):
        '''
        Analyze Bollinger Bands for buy/sell signals
        
        :param row: Data row with Close, BB_upper, BB_middle, BB_lower
        :type row: pd.Series
        :return: ('BUY', 'HOLD', 'SELL')
        '''
        close = row.get('Close', np.nan)
        bb_upper = row.get('BB_upper', np.nan)
        bb_lower = row.get('BB_lower', np.nan)
        
        if pd.isna(close) or pd.isna(bb_upper) or pd.isna(bb_lower):
            return 'HOLD', 0.5
        
        close = float(close)
        bb_upper = float(bb_upper)
        bb_lower = float(bb_lower)
        
        # Price near lower band - potential buy
        if close <= bb_lower * 1.02:  # Within 2% of lower band
            strength = (bb_lower - close) / (bb_upper - bb_lower) if (bb_upper - bb_lower) != 0 else 0
            return 'BUY', min(strength + 0.3, 1.0)
        
        # Price near upper band - potential sell
        elif close >= bb_upper * 0.98:  # Within 2% of upper band
            strength = (close - bb_upper) / (bb_upper - bb_lower) if (bb_upper - bb_lower) != 0 else 0
            return 'SELL', min(strength + 0.3, 1.0)
        
        else:
            return 'HOLD', 0.5
    
    def analyze_moving_averages(self, row: pd.Series):
        '''
        Analyze SMA for trend signals
        
        :param row: Data row with Close, SMA_20, SMA_50, SMA_200
        :type row: pd.Series
        :return: ('BUY', 'HOLD', 'SELL')
        '''
        close = row.get('Close', np.nan)
        sma_20 = row.get('SMA_20', np.nan)
        sma_50 = row.get('SMA_50', np.nan)
        sma_200 = row.get('SMA_200', np.nan)
        
        if pd.isna(close) or pd.isna(sma_20) or pd.isna(sma_50):
            return 'HOLD', 0.5
        
        close = float(close)
        sma_20 = float(sma_20)
        sma_50 = float(sma_50)
        sma_200 = float(sma_200) if not pd.isna(sma_200) else None
        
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
    
    def generate_recommendation(self, ticker: str):
        '''
        Generate a buy/sell/hold recommendation for a ticker
        
        :param ticker: Ticker symbol
        :type ticker: str
        :return: Dictionary with recommendation and analysis
        '''
        # Ensure features are computed
        save_features_to_csv(ticker)
        
        # Get latest data
        latest_data = self.get_latest_data(ticker)
        if latest_data is None:
            return {
                'ticker': ticker,
                'recommendation': 'HOLD',
                'confidence': 0.0,
                'signal_breakdown': {},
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
        hold_score = sum(strength * weight for signal, strength, weight in signals if signal == 'HOLD')
        
        # Determine final recommendation
        if buy_score > sell_score and buy_score > 0.4:
            final_recommendation = 'BUY'
            confidence = min(buy_score, 1.0)
        elif sell_score > buy_score and sell_score > 0.4:
            final_recommendation = 'SELL'
            confidence = min(sell_score, 1.0)
        else:
            final_recommendation = 'HOLD'
            # More accurate confidence for HOLD: closer buy/sell scores = lower confidence
            confidence = round(1 - abs(buy_score - sell_score), 3)
        
        return {
            'ticker': ticker,
            'recommendation': final_recommendation,
            'confidence': round(confidence, 3),
            'signal_breakdown': {
                'RSI': {'signal': rsi_signal, 'value': round(float(latest_data.get('RSI', 0)), 2)},
                'MACD': {'signal': macd_signal, 'value': round(float(latest_data.get('MACD', 0)), 4)},
                'Bollinger_Bands': {'signal': bb_signal},
                'Moving_Averages': {'signal': sma_signal},
            },
            'price': round(float(latest_data.get('Close', 0)), 2),
            'price_change_pct': round(float(latest_data.get('Price_Change', 0)), 2)
        }
    
    def recommend_multiple(self, tickers: list):
        '''
        Generate recommendations for multiple tickers
        
        :param tickers: List of ticker symbols
        :type tickers: list
        :return: List of recommendations sorted by confidence (BUY first)
        '''
        recommendations = []
        print(f"Analyzing {len(tickers)} tickers for recommendations...")
        
        for ticker in tickers:
            rec = self.generate_recommendation(ticker)
            recommendations.append(rec)
            print(f"  ✓ {ticker}: {rec['recommendation']} (confidence: {rec['confidence']})")
        
        # Sort by recommendation priority and confidence
        rec_priority = {'BUY': 0, 'HOLD': 1, 'SELL': 2}
        recommendations.sort(
            key=lambda x: (rec_priority[x['recommendation']], -x['confidence'])
        )
        
        return recommendations
    
    def print_recommendation(self, rec: dict):
        '''
        Pretty print a recommendation
        
        :param rec: Recommendation dictionary
        :type rec: dict
        '''
        ticker = rec['ticker']
        recommendation = rec['recommendation']
        confidence = rec['confidence']
        price = rec.get('price', 'N/A')
        price_change = rec.get('price_change_pct', 'N/A')
        
        print(f"\n{'='*60}")
        print(f"Stock: {ticker}")
        print(f"Current Price: ${price}")
        print(f"24h Price Change: {price_change}%")
        print(f"\nRecommendation: {recommendation}")
        print(f"Confidence: {confidence * 100:.1f}%")
        print(f"\nSignal Breakdown:")
        for indicator, data in rec.get('signal_breakdown', {}).items():
            print(f"  {indicator}: {data.get('signal', 'N/A')} (value: {data.get('value', 'N/A')})")
        print(f"{'='*60}")


if __name__ == "__main__":
    # Example usage
    from get_stock_data import SP500_TICKERS
    
    recommender = StockRecommendationSystem()
    
    # Test with a single ticker
    print("\n--- Single Ticker Analysis ---")
    rec = recommender.generate_recommendation('AAPL')
    recommender.print_recommendation(rec)
    
    # Test with multiple tickers
    print("\n--- Multiple Tickers Analysis ---")
    tickers_to_analyze = SP500_TICKERS[:5]  # Analyze first 5 tickers
    recommendations = recommender.recommend_multiple(tickers_to_analyze)
    
    print("\n\n--- Top Recommendations ---")
    for rec in recommendations[:5]:  # Show top 5
        recommender.print_recommendation(rec)
