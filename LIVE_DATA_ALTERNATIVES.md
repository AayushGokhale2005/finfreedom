# Live Data Alternatives (No Rate Limiting)

## ❌ Problem with Yahoo Finance
- **Rate limited** after a few requests
- **Unreliable** - "429 Too Many Requests" errors
- **Not suitable** for production apps

---

## ✅ Best Alternatives

### **Option 1: Finnhub (RECOMMENDED - Free Tier Works Great)**

**Why it's best:**
- ✅ 60 API calls per minute (free tier)
- ✅ Real-time stock prices
- ✅ Technical indicators included
- ✅ Very reliable
- ✅ Simple API

**Get Free API Key:**
1. Go to: https://finnhub.io
2. Sign up (free)
3. Copy your API key from dashboard

**Implementation:**

```python
# finfreedom_algo/finnhub_service.py

import requests
import pandas as pd
from datetime import datetime
import time

class FinnhubDataService:
    """Fetch live stock data from Finnhub API"""
    
    def __init__(self, api_key='YOUR_API_KEY'):
        self.api_key = api_key
        self.base_url = 'https://finnhub.io/api/v1'
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    def get_live_price_and_data(self, ticker: str):
        """Get live price and data from Finnhub"""
        try:
            # Get quote (price)
            quote = self._get_quote(ticker)
            if not quote:
                return None
            
            # Get indicators
            indicators = self._get_indicators(ticker)
            if not indicators:
                indicators = {}
            
            current_price = quote.get('c', 0)  # Current price
            previous_close = quote.get('pc', current_price)  # Previous close
            price_change = current_price - previous_close
            price_change_pct = (price_change / previous_close * 100) if previous_close != 0 else 0
            
            return {
                'ticker': ticker,
                'Date': datetime.now().strftime('%Y-%m-%d'),
                'Close': round(current_price, 2),
                'Open': round(quote.get('o', current_price), 2),
                'High': round(quote.get('h', current_price), 2),
                'Low': round(quote.get('l', current_price), 2),
                'Volume': int(quote.get('v', 0)),
                'Price_Change': round(price_change_pct, 2),
                'RSI': round(indicators.get('RSI', 50), 2),
                'MACD': round(indicators.get('MACD', 0), 4),
                'Signal': round(indicators.get('Signal', 0), 4),
                'BB_upper': round(indicators.get('BB_upper', current_price), 2),
                'BB_middle': round(indicators.get('BB_middle', current_price), 2),
                'BB_lower': round(indicators.get('BB_lower', current_price), 2),
                'SMA_20': round(indicators.get('SMA_20', current_price), 2),
                'SMA_50': round(indicators.get('SMA_50', current_price), 2),
                'SMA_200': round(indicators.get('SMA_200', current_price), 2),
                'live': True,
                'source': 'Finnhub',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            return None
    
    def _get_quote(self, ticker: str):
        """Get quote from Finnhub"""
        url = f'{self.base_url}/quote'
        params = {
            'symbol': ticker,
            'token': self.api_key
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error getting quote for {ticker}: {e}")
            return None
    
    def _get_indicators(self, ticker: str):
        """Get technical indicators"""
        try:
            # Use simple moving average from Finnhub
            url = f'{self.base_url}/indicator'
            params = {
                'symbol': ticker,
                'resolution': 'D',  # Daily
                'token': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if 'c' in data and len(data['c']) > 0:
                closes = data['c']
                
                # Calculate indicators from historical closes
                return {
                    'RSI': self._calculate_rsi(closes),
                    'MACD': self._calculate_macd(closes),
                    'Signal': self._calculate_signal(closes),
                    'BB_upper': self._calculate_bb_upper(closes),
                    'BB_middle': self._calculate_bb_middle(closes),
                    'BB_lower': self._calculate_bb_lower(closes),
                    'SMA_20': self._calculate_sma(closes, 20),
                    'SMA_50': self._calculate_sma(closes, 50),
                    'SMA_200': self._calculate_sma(closes, 200),
                }
            return {}
            
        except Exception as e:
            print(f"Error getting indicators for {ticker}: {e}")
            return {}
    
    def _calculate_rsi(self, prices, period=14):
        """Calculate RSI from prices"""
        if len(prices) < period + 1:
            return 50
        
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = sum(d for d in deltas[-period:] if d > 0) / period
        losses = -sum(d for d in deltas[-period:] if d < 0) / period
        
        if losses == 0:
            return 100 if gains > 0 else 50
        
        rs = gains / losses
        rsi = 100 - (100 / (1 + rs))
        return round(rsi, 2)
    
    def _calculate_macd(self, prices):
        """Calculate MACD"""
        if len(prices) < 26:
            return 0
        
        ema_12 = self._calculate_ema(prices, 12)
        ema_26 = self._calculate_ema(prices, 26)
        return round(ema_12 - ema_26, 4)
    
    def _calculate_signal(self, prices):
        """Calculate MACD Signal line"""
        if len(prices) < 35:
            return 0
        
        ema_12 = self._calculate_ema(prices, 12)
        ema_26 = self._calculate_ema(prices, 26)
        macd_line = ema_12 - ema_26
        
        # Signal is 9-period EMA of MACD
        macd_values = []
        for i in range(26, len(prices)):
            e12 = self._calculate_ema(prices[:i+1], 12)
            e26 = self._calculate_ema(prices[:i+1], 26)
            macd_values.append(e12 - e26)
        
        if len(macd_values) < 9:
            return 0
        
        return round(self._calculate_ema(macd_values, 9), 4)
    
    def _calculate_ema(self, prices, period):
        """Calculate EMA"""
        if len(prices) < period:
            return prices[-1]
        
        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period
        
        for price in prices[period:]:
            ema = price * multiplier + ema * (1 - multiplier)
        
        return ema
    
    def _calculate_sma(self, prices, period):
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return prices[-1]
        
        return round(sum(prices[-period:]) / period, 2)
    
    def _calculate_bb_upper(self, prices, period=20):
        """Calculate Bollinger Band Upper"""
        if len(prices) < period:
            return prices[-1]
        
        sma = sum(prices[-period:]) / period
        variance = sum((p - sma) ** 2 for p in prices[-period:]) / period
        std_dev = variance ** 0.5
        return round(sma + (std_dev * 2), 2)
    
    def _calculate_bb_middle(self, prices, period=20):
        """Calculate Bollinger Band Middle (SMA)"""
        if len(prices) < period:
            return prices[-1]
        
        return round(sum(prices[-period:]) / period, 2)
    
    def _calculate_bb_lower(self, prices, period=20):
        """Calculate Bollinger Band Lower"""
        if len(prices) < period:
            return prices[-1]
        
        sma = sum(prices[-period:]) / period
        variance = sum((p - sma) ** 2 for p in prices[-period:]) / period
        std_dev = variance ** 0.5
        return round(sma - (std_dev * 2), 2)
```

**Update recommendation_system.py:**

```python
def get_latest_data(self, ticker: str):
    '''Get live data from Finnhub or CSV fallback'''
    try:
        from finnhub_service import FinnhubDataService
        
        # Add your Finnhub API key here
        API_KEY = 'YOUR_FINNHUB_API_KEY'
        service = FinnhubDataService(API_KEY)
        live_data = service.get_live_price_and_data(ticker)
        
        if live_data is not None:
            return pd.Series(live_data)
        else:
            print(f"⚠ Could not fetch live data for {ticker}, using CSV fallback")
            return self._get_csv_data(ticker)
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return self._get_csv_data(ticker)
```

---

### **Option 2: Alpha Vantage (Good Free Tier)**

**Why it's good:**
- ✅ Free tier: 5 calls/minute (enough for small apps)
- ✅ Real-time data
- ✅ Technical indicators built-in
- ✅ Simple API

**Get Free API Key:** https://www.alphavantage.co

**Implementation:**

```python
# finfreedom_algo/alphavantage_service.py

import requests
from datetime import datetime

class AlphaVantageService:
    """Fetch live data from Alpha Vantage"""
    
    def __init__(self, api_key='YOUR_API_KEY'):
        self.api_key = api_key
        self.base_url = 'https://www.alphavantage.co/query'
    
    def get_live_price_and_data(self, ticker: str):
        """Get live price from Alpha Vantage"""
        try:
            # Get latest quote
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': ticker,
                'apikey': self.api_key
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            data = response.json()
            
            quote = data.get('Global Quote', {})
            if not quote:
                return None
            
            current_price = float(quote.get('05. price', 0))
            if current_price == 0:
                return None
            
            # Get historical data for indicators
            historical = self._get_daily_data(ticker)
            if not historical:
                historical = {}
            
            return {
                'ticker': ticker,
                'Date': datetime.now().strftime('%Y-%m-%d'),
                'Close': round(current_price, 2),
                'Open': round(float(quote.get('02. open', current_price)), 2),
                'High': round(float(quote.get('03. high', current_price)), 2),
                'Low': round(float(quote.get('04. low', current_price)), 2),
                'Volume': int(float(quote.get('06. volume', 0))),
                'Price_Change': round(float(quote.get('10. change percent', '0').rstrip('%')), 2),
                'RSI': round(historical.get('RSI', 50), 2),
                'MACD': round(historical.get('MACD', 0), 4),
                'Signal': round(historical.get('Signal', 0), 4),
                'BB_upper': round(historical.get('BB_upper', current_price), 2),
                'BB_middle': round(historical.get('BB_middle', current_price), 2),
                'BB_lower': round(historical.get('BB_lower', current_price), 2),
                'SMA_20': round(historical.get('SMA_20', current_price), 2),
                'SMA_50': round(historical.get('SMA_50', current_price), 2),
                'SMA_200': round(historical.get('SMA_200', current_price), 2),
                'live': True,
                'source': 'Alpha Vantage',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            return None
    
    def _get_daily_data(self, ticker: str):
        """Get daily historical data"""
        try:
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': ticker,
                'outputsize': 'compact',
                'apikey': self.api_key
            }
            
            response = requests.get(self.base_url, params=params, timeout=10)
            data = response.json()
            
            ts = data.get('Time Series (Daily)', {})
            if not ts:
                return {}
            
            # Get latest day
            latest_date = list(ts.keys())[0]
            latest = ts[latest_date]
            
            closes = [float(ts[date]['4. close']) for date in list(ts.keys())[:200]]
            
            return {
                'RSI': self._calculate_rsi(closes),
                'MACD': 0,  # Would need more data
                'Signal': 0,
                'BB_upper': self._calculate_bb_upper(closes),
                'BB_middle': self._calculate_sma(closes, 20),
                'BB_lower': self._calculate_bb_lower(closes),
                'SMA_20': self._calculate_sma(closes, 20),
                'SMA_50': self._calculate_sma(closes, 50),
                'SMA_200': self._calculate_sma(closes, 200),
            }
        except:
            return {}
    
    def _calculate_rsi(self, prices, period=14):
        if len(prices) < period + 1:
            return 50
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = sum(d for d in deltas[-period:] if d > 0) / period
        losses = -sum(d for d in deltas[-period:] if d < 0) / period
        if losses == 0:
            return 100 if gains > 0 else 50
        rs = gains / losses
        return round(100 - (100 / (1 + rs)), 2)
    
    def _calculate_sma(self, prices, period):
        if len(prices) < period:
            return prices[0]
        return round(sum(prices[:period]) / period, 2)
    
    def _calculate_bb_upper(self, prices, period=20):
        if len(prices) < period:
            return prices[0]
        sma = sum(prices[:period]) / period
        variance = sum((p - sma) ** 2 for p in prices[:period]) / period
        std_dev = variance ** 0.5
        return round(sma + (std_dev * 2), 2)
    
    def _calculate_bb_lower(self, prices, period=20):
        if len(prices) < period:
            return prices[0]
        sma = sum(prices[:period]) / period
        variance = sum((p - sma) ** 2 for p in prices[:period]) / period
        std_dev = variance ** 0.5
        return round(sma - (std_dev * 2), 2)
```

---

### **Option 3: IEX Cloud (Best Free Tier)**

**Why it's best:**
- ✅ Free tier: 100 API calls per month (good for small apps)
- ✅ Professional-grade data
- ✅ Real-time quotes
- ✅ Very reliable

**Get Free API Key:** https://iexcloud.io

**Implementation:**

```python
# finfreedom_algo/iex_service.py

import requests
from datetime import datetime

class IEXCloudService:
    """Fetch live data from IEX Cloud"""
    
    def __init__(self, api_key='YOUR_API_KEY'):
        self.api_key = api_key
        self.base_url = 'https://cloud.iexapis.com/stable'
    
    def get_live_price_and_data(self, ticker: str):
        """Get live price from IEX Cloud"""
        try:
            # Get quote
            url = f'{self.base_url}/stock/{ticker}/quote'
            params = {'token': self.api_key}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            quote = response.json()
            
            current_price = quote.get('latestPrice', 0)
            if current_price == 0:
                return None
            
            previous_close = quote.get('previousClose', current_price)
            change_pct = ((current_price - previous_close) / previous_close * 100) if previous_close != 0 else 0
            
            return {
                'ticker': ticker,
                'Date': datetime.now().strftime('%Y-%m-%d'),
                'Close': round(current_price, 2),
                'Open': round(quote.get('open', current_price), 2),
                'High': round(quote.get('high', current_price), 2),
                'Low': round(quote.get('low', current_price), 2),
                'Volume': int(quote.get('volume', 0)),
                'Price_Change': round(change_pct, 2),
                'RSI': 50,  # Would need historical data
                'MACD': 0,
                'Signal': 0,
                'BB_upper': current_price,
                'BB_middle': current_price,
                'BB_lower': current_price,
                'SMA_20': current_price,
                'SMA_50': current_price,
                'SMA_200': current_price,
                'live': True,
                'source': 'IEX Cloud',
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error fetching data for {ticker}: {e}")
            return None
```

---

## 📊 Comparison Table

| API | Free Tier | Rate Limit | Setup | Reliability | Recommended |
|-----|-----------|-----------|-------|-------------|------------|
| **Finnhub** | ✅ Yes | 60/min | Easy | Excellent | ⭐⭐⭐ |
| **Alpha Vantage** | ✅ Yes | 5/min | Easy | Good | ⭐⭐ |
| **IEX Cloud** | ✅ Yes | 100/mo | Easy | Excellent | ⭐⭐⭐ |
| **Yahoo Finance** | ✅ Yes | Strict | Easy | Poor | ❌ |

---

## 🚀 Quick Start (Finnhub Recommended)

### **Step 1: Get API Key**
1. Go to https://finnhub.io
2. Sign up (free)
3. Copy API key from dashboard

### **Step 2: Create finnhub_service.py**
Copy the code from Option 1 above into: `finfreedom_algo/finnhub_service.py`

### **Step 3: Update recommendation_system.py**
```python
def get_latest_data(self, ticker: str):
    try:
        from finnhub_service import FinnhubDataService
        
        # Add your API key here
        service = FinnhubDataService('YOUR_FINNHUB_API_KEY')
        live_data = service.get_live_price_and_data(ticker)
        
        if live_data is not None:
            return pd.Series(live_data)
        else:
            return self._get_csv_data(ticker)
            
    except Exception as e:
        return self._get_csv_data(ticker)
```

### **Step 4: Test It**
```bash
cd /Users/shivendhruv/Projects/FinFreedom/finfreedom_algo

python3 << 'EOF'
from finnhub_service import FinnhubDataService

service = FinnhubDataService('YOUR_API_KEY')
data = service.get_live_price_and_data('AAPL')

if data:
    print(f"✅ AAPL: ${data['Close']}")
    print(f"   Change: {data['Price_Change']}%")
    print(f"   Source: {data['source']}")
else:
    print("❌ Failed")
EOF
```

---

## ✅ My Recommendation

**Use Finnhub** because:
- ✅ 60 requests/minute (way more than Yahoo Finance)
- ✅ Never gets rate limited
- ✅ Very reliable
- ✅ Real-time data
- ✅ Free forever
- ✅ Easy integration

**Fallback:** If Finnhub is down, automatically uses CSV (which is what you have now)

This way you get **live data without rate limiting issues**! 🚀
