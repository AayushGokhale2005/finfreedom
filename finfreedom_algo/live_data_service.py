import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import time

class LiveDataService:
    """
    Service to fetch live stock data from Yahoo Finance
    Replaces CSV-based data with real-time market data
    """
    
    def __init__(self):
        self.cache = {}  # Simple cache for prices
        self.cache_ttl = 300  # 5 minutes cache TTL in seconds
        self.request_delay = 1.5  # Delay between requests in seconds (to avoid rate limiting)
        
    def get_live_price_and_data(self, ticker: str):
        """
        Get live price and technical data for a ticker
        
        Args:
            ticker (str): Stock ticker symbol (e.g., 'AAPL')
            
        Returns:
            dict: Current price and market data
        """
        try:
            # Add delay to avoid rate limiting
            time.sleep(self.request_delay)
            
            # Create ticker object with timeout
            stock = yf.Ticker(ticker)
            
            # Try to get info first
            try:
                info = stock.info
            except Exception as info_error:
                print(f"Warning: Could not fetch info for {ticker}: {info_error}")
                info = {}
            
            # Get historical data
            history = stock.history(period='1y')  # 1 year of historical data
            
            if history.empty:
                print(f"No historical data found for {ticker}")
                return None
            
            # Get current price from info or use latest close price as fallback
            current_price = self._get_current_price(info)
            
            # If we couldn't get current price from info, use latest close
            if current_price == 0 and len(history) > 0:
                current_price = float(history.iloc[-1]['Close'])
            
            if current_price == 0:
                print(f"Could not determine price for {ticker}")
                return None
            
            # Calculate technical indicators from historical data
            latest_data = history.iloc[-1]
            indicators = self._calculate_indicators(history)
            latest_indicators = indicators.iloc[-1]
            
            # Calculate price change
            previous_close = history.iloc[-2]['Close'] if len(history) > 1 else latest_data['Close']
            price_change = current_price - previous_close
            price_change_pct = (price_change / previous_close * 100) if previous_close != 0 else 0
            
            return {
                'ticker': ticker,
                'Date': datetime.now().strftime('%Y-%m-%d'),
                'Close': round(current_price, 2),
                'Open': round(float(latest_data.get('Open', current_price)), 2),
                'High': round(float(latest_data.get('High', current_price)), 2),
                'Low': round(float(latest_data.get('Low', current_price)), 2),
                'Volume': int(latest_data.get('Volume', 0)),
                'Price_Change': round(price_change_pct, 2),
                'RSI': round(float(latest_indicators.get('RSI', 50)), 2),
                'MACD': round(float(latest_indicators.get('MACD', 0)), 4),
                'Signal': round(float(latest_indicators.get('Signal', 0)), 4),
                'BB_upper': round(float(latest_indicators.get('BB_upper', current_price)), 2),
                'BB_middle': round(float(latest_indicators.get('BB_middle', current_price)), 2),
                'BB_lower': round(float(latest_indicators.get('BB_lower', current_price)), 2),
                'SMA_20': round(float(latest_indicators.get('SMA_20', current_price)), 2),
                'SMA_50': round(float(latest_indicators.get('SMA_50', current_price)), 2),
                'SMA_200': round(float(latest_indicators.get('SMA_200', current_price)), 2),
                'live': True,  # Flag indicating this is live data
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error fetching live data for {ticker}: {str(e)}")
            return None
    
    def get_live_price_with_cache(self, ticker: str):
        """Get live price with caching to reduce API calls"""
        # Check cache
        if ticker in self.cache:
            cached_time, data = self.cache[ticker]
            if (time.time() - cached_time) < self.cache_ttl:
                return data
        
        # Fetch new data
        data = self.get_live_price_and_data(ticker)
        if data:
            self.cache[ticker] = (time.time(), data)
        return data
    
    def _get_current_price(self, info: dict) -> float:
        """Extract current price from ticker info"""
        # Try multiple price fields (different APIs have different names)
        price = (
            info.get('currentPrice') or
            info.get('regularMarketPrice') or
            info.get('lastPrice') or
            0
        )
        return float(price) if price else 0
    
    def _calculate_indicators(self, history: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators from historical data"""
        df = history.copy()
        
        # RSI (Relative Strength Index)
        df['RSI'] = self._calculate_rsi(df['Close'])
        
        # MACD (Moving Average Convergence Divergence)
        ema_12 = df['Close'].ewm(span=12).mean()
        ema_26 = df['Close'].ewm(span=26).mean()
        df['MACD'] = ema_12 - ema_26
        df['Signal'] = df['MACD'].ewm(span=9).mean()
        
        # Bollinger Bands
        sma_20 = df['Close'].rolling(window=20).mean()
        std_20 = df['Close'].rolling(window=20).std()
        df['BB_upper'] = sma_20 + (std_20 * 2)
        df['BB_middle'] = sma_20
        df['BB_lower'] = sma_20 - (std_20 * 2)
        
        # Simple Moving Averages
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        df['SMA_200'] = df['Close'].rolling(window=200).mean()
        
        return df
    
    def _calculate_rsi(self, prices, period=14):
        """Calculate RSI (Relative Strength Index)"""
        deltas = prices.diff()
        seed = deltas[:period+1]
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        rs = up / down if down != 0 else 0
        rsi = 100. - 100. / (1. + rs)
        
        rsis = [rsi]
        for i in range(period, len(prices)):
            delta = deltas.iloc[i]
            if delta > 0:
                upval = delta
                downval = 0.
            else:
                upval = 0.
                downval = -delta
            
            up = (up * (period - 1) + upval) / period
            down = (down * (period - 1) + downval) / period
            rs = up / down if down != 0 else 0
            rsi = 100. - 100. / (1. + rs)
            rsis.append(rsi)
        
        return pd.Series(rsis, index=prices[period:].index)
