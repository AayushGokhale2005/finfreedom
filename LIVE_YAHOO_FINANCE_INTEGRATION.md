# How to Make Stock Prices Live Using Yahoo Finance

## 🎯 Overview

This guide shows you how to integrate **live Yahoo Finance data** into FinFreedom's recommendation algorithm, replacing the static CSV files with real-time market prices.

---

## 📊 Current vs. Live Architecture

### **Current Flow:**
```
CSV File (Static)
    ↓
get_latest_data('AAPL')
    ↓
Read last row
    ↓
Price: $280.70 (Dec 6, 2024)
```

### **Live Flow (Yahoo Finance):**
```
Yahoo Finance API (Live)
    ↓
yfinance.Ticker('AAPL')
    ↓
Fetch current price + indicators
    ↓
Price: $250.00 (Current market price)
```

---

## ✅ Step-by-Step Implementation

### **Step 1: Update requirements.txt**

Your `backend/requirements.txt` already has `yfinance`, so you're good! If not, add:

```bash
pip install yfinance pandas numpy scikit-learn
```

Verify it's installed:
```bash
pip list | grep yfinance
```

---

### **Step 2: Create a New Live Data Service**

Create a new file: `finfreedom_algo/live_data_service.py`

```python
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os

class LiveDataService:
    """
    Service to fetch live stock data from Yahoo Finance
    Replaces CSV-based data with real-time market data
    """
    
    def __init__(self):
        self.cache = {}  # Simple cache for prices
        self.cache_ttl = 300  # 5 minutes cache TTL in seconds
        
    def get_live_price_and_data(self, ticker: str):
        """
        Get live price and technical data for a ticker
        
        Args:
            ticker (str): Stock ticker symbol (e.g., 'AAPL')
            
        Returns:
            dict: Current price and market data
        """
        try:
            # Create ticker object
            stock = yf.Ticker(ticker)
            
            # Get live data
            info = stock.info
            history = stock.history(period='1y')  # 1 year of historical data
            
            if history.empty:
                raise ValueError(f"No data found for {ticker}")
            
            # Get current price
            current_price = self._get_current_price(info)
            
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
                'Close': current_price,
                'Open': latest_data.get('Open', current_price),
                'High': latest_data.get('High', current_price),
                'Low': latest_data.get('Low', current_price),
                'Volume': latest_data.get('Volume', 0),
                'Price_Change': round(price_change_pct, 2),
                'RSI': round(latest_indicators.get('RSI', 50), 2),
                'MACD': round(latest_indicators.get('MACD', 0), 2),
                'Signal': round(latest_indicators.get('Signal', 0), 2),
                'BB_upper': round(latest_indicators.get('BB_upper', current_price), 2),
                'BB_middle': round(latest_indicators.get('BB_middle', current_price), 2),
                'BB_lower': round(latest_indicators.get('BB_lower', current_price), 2),
                'SMA_20': round(latest_indicators.get('SMA_20', current_price), 2),
                'SMA_50': round(latest_indicators.get('SMA_50', current_price), 2),
                'SMA_200': round(latest_indicators.get('SMA_200', current_price), 2),
                'live': True,  # Flag indicating this is live data
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"Error fetching live data for {ticker}: {str(e)}")
            return None
    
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
```

---

### **Step 3: Modify the Recommendation System**

Edit: `finfreedom_algo/recommendation_system.py`

**Replace the `get_latest_data()` method:**

```python
# OLD CODE (CSV-based):
def get_latest_data(self, ticker: str):
    '''Get the latest row of data for a ticker'''
    foldername = 'training_data'
    filename = f'{ticker}_historical_data.csv'
    fullpath = os.path.join(foldername, filename)
    
    df = pd.read_csv(fullpath)
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df = df.dropna(subset=['Close'])
    
    return df.iloc[-1]  # Return LATEST ROW


# NEW CODE (Live Yahoo Finance):
def get_latest_data(self, ticker: str):
    '''Get the latest row of data for a ticker - LIVE from Yahoo Finance'''
    from live_data_service import LiveDataService
    
    live_service = LiveDataService()
    live_data = live_service.get_live_price_and_data(ticker)
    
    if live_data is None:
        # Fallback to CSV if live data fails
        print(f"Warning: Could not fetch live data for {ticker}, using CSV fallback")
        foldername = 'training_data'
        filename = f'{ticker}_historical_data.csv'
        fullpath = os.path.join(foldername, filename)
        
        df = pd.read_csv(fullpath)
        df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
        df = df.dropna(subset=['Close'])
        return df.iloc[-1]
    
    # Convert live data dict to pandas Series for compatibility
    return pd.Series(live_data)
```

---

### **Step 4: Update Backend Service**

Edit: `backend/app/services/recommendation_service.py`

**Replace the `get_latest_data()` method similarly:**

```python
def get_latest_data(self, ticker: str) -> Optional[pd.Series]:
    '''Get the latest row of data for a ticker - LIVE from Yahoo Finance'''
    try:
        # Import at function level to avoid circular imports
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../finfreedom_algo'))
        
        from live_data_service import LiveDataService
        
        live_service = LiveDataService()
        live_data = live_service.get_live_price_and_data(ticker)
        
        if live_data is None:
            # Fallback to CSV if live data fails
            print(f"Warning: Could not fetch live data for {ticker}, using CSV fallback")
            filename = f'{ticker}_historical_data.csv'
            fullpath = os.path.join(self.data_path, filename)
            
            df = pd.read_csv(fullpath)
            df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
            df = df.dropna(subset=['Close'])
            return df.iloc[-1]
        
        # Convert live data dict to pandas Series for compatibility
        return pd.Series(live_data)
        
    except Exception as e:
        print(f"Error fetching data for {ticker}: {str(e)}")
        return None
```

---

### **Step 5: Test the Live Integration**

Run this test in the terminal:

```bash
cd /Users/shivendhruv/Projects/FinFreedom/finfreedom_algo

python3 << 'EOF'
from live_data_service import LiveDataService
import json

print("=" * 70)
print("TESTING LIVE YAHOO FINANCE INTEGRATION")
print("=" * 70)
print()

service = LiveDataService()

# Test with a few stocks
tickers = ['AAPL', 'MSFT', 'GOOGL']

for ticker in tickers:
    print(f"\n📊 Fetching live data for {ticker}...")
    data = service.get_live_price_and_data(ticker)
    
    if data:
        print(f"✓ Ticker: {data['ticker']}")
        print(f"✓ Current Price: ${data['Close']}")
        print(f"✓ Price Change: {data['Price_Change']}%")
        print(f"✓ RSI: {data['RSI']}")
        print(f"✓ MACD: {data['MACD']}")
        print(f"✓ Timestamp: {data['timestamp']}")
        print(f"✓ Live Data: {data['live']}")
    else:
        print(f"✗ Failed to fetch data for {ticker}")

print("\n" + "=" * 70)
print("✅ LIVE DATA TEST COMPLETED")
print("=" * 70)
EOF
```

---

## 🔄 Alternative Approaches

### **Option 1: Hybrid (Live Prices + CSV Indicators)**

```python
def get_latest_data(self, ticker: str):
    '''Hybrid: Live prices, CSV-based indicators'''
    
    # Get live price
    stock = yf.Ticker(ticker)
    info = stock.info
    live_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
    
    # Get indicators from CSV (historical)
    df = pd.read_csv(f'{ticker}_historical_data.csv')
    latest_csv_data = df.iloc[-1]
    
    # Combine: use live price, CSV indicators
    return pd.Series({
        'Close': live_price,  # ← LIVE
        'Price_Change': latest_csv_data['Price_Change'],  # ← CSV
        'RSI': latest_csv_data['RSI'],  # ← CSV
        'MACD': latest_csv_data['MACD'],  # ← CSV
        'SMA_20': latest_csv_data['SMA_20'],  # ← CSV
        # ... other indicators from CSV
    })
```

**Pros:** Fast (CSV reads are quick), current prices
**Cons:** Indicators lag behind price changes

---

### **Option 2: Background Job (Daily CSV Updates)**

```python
# schedule_updates.py
import schedule
import time
import yfinance as yf
import pandas as pd

def update_csv_daily():
    """Update all CSV files daily with latest Yahoo Finance data"""
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'JPM', 'V', 'MA']
    
    for ticker in tickers:
        try:
            # Download latest year of data
            df = yf.download(ticker, progress=False)
            df.to_csv(f'training_data/{ticker}_historical_data.csv')
            print(f"✓ Updated {ticker}")
        except Exception as e:
            print(f"✗ Failed to update {ticker}: {e}")

# Schedule to run at 4 PM ET (after market close)
schedule.every().weekday().at("16:00").do(update_csv_daily)

while True:
    schedule.run_pending()
    time.sleep(60)
```

Run as a background service:
```bash
nohup python3 schedule_updates.py > update_log.txt 2>&1 &
```

**Pros:** Consistent data, preserves history
**Cons:** Only daily updates, not live

---

### **Option 3: Real-Time Streaming (Most Complex)**

```python
from alpaca.data.live import StockDataStream

async def stream_live_prices():
    """Stream live prices using Alpaca API (requires paid API key)"""
    stream = StockDataStream(api_key='YOUR_KEY')
    
    async def price_update(data):
        # Update price cache in real-time
        update_recommendation_cache(data.symbol, data.ask_price)
    
    stream.subscribe_quotes(price_update, ['AAPL', 'MSFT', 'GOOGL'])
    await stream.run()
```

**Pros:** True real-time
**Cons:** Expensive API, complex setup, requires infrastructure

---

## 📋 Comparison Table

| Method | Live? | Speed | Cost | Setup | Coverage |
|--------|-------|-------|------|-------|----------|
| **CSV (Current)** | ❌ No | ⚡ Fast | Free | Easy | Limited |
| **Yahoo Finance (Step 2)** | ✅ Yes | 🟡 Medium | Free | Medium | 5000+ |
| **Hybrid (Option 1)** | ⚠️ Partial | ⚡ Fast | Free | Medium | Varies |
| **Daily Updates (Option 2)** | ⚠️ Daily | ⚡ Fast | Free | Hard | Limited |
| **Alpaca Streaming (Option 3)** | ✅ Yes | ⚡ Very Fast | Paid | Complex | Good |

---

## 🔌 API Rate Limits

**Yahoo Finance (yfinance):**
- Free tier: ~2,000 requests/hour
- No API key needed
- Throttling handled automatically
- Suitable for: Small-medium apps

**Alpaca:**
- Paid plan: Unlimited
- ~$50-500/month depending on features
- Suitable for: Production trading

**IEX Cloud:**
- Free tier: 100/month
- Paid: ~$9-99/month
- Suitable for: Professional apps

---

## ⚠️ Important Considerations

### **1. Cache Strategy**

```python
class LiveDataService:
    def __init__(self):
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes
    
    def get_live_price_with_cache(self, ticker):
        # Check cache
        if ticker in self.cache:
            cached_time, data = self.cache[ticker]
            if (time.time() - cached_time) < self.cache_ttl:
                return data
        
        # Fetch new data
        data = self.get_live_price_and_data(ticker)
        self.cache[ticker] = (time.time(), data)
        return data
```

### **2. Error Handling**

```python
def get_latest_data(self, ticker: str):
    try:
        return live_service.get_live_price_and_data(ticker)
    except requests.ConnectionError:
        print("Network error, using CSV fallback")
        return self._get_csv_data(ticker)
    except ValueError:
        print(f"Invalid ticker {ticker}")
        return None
```

### **3. Market Hours**

```python
from datetime import datetime, time

# Only fetch during market hours
now = datetime.now().time()
if time(9, 30) <= now <= time(16, 0):  # US market hours
    live_data = service.get_live_price_and_data(ticker)
else:
    # Use previous close from CSV
    csv_data = get_csv_data(ticker)
```

---

## 🚀 Next Steps

1. **Create `live_data_service.py`** with the code from Step 2
2. **Test the service** with the test code from Step 5
3. **Update recommendation system** with the code from Step 3
4. **Update backend service** with the code from Step 4
5. **Test the API endpoint:**
   ```bash
   curl http://localhost:8000/api/stocks/AAPL/recommendations | python3 -m json.tool
   ```
6. **Check that prices are now live** by comparing with Yahoo Finance

---

## 📊 Example Output (Live vs CSV)

### **Before (CSV):**
```json
{
  "ticker": "AAPL",
  "price": 280.70,
  "price_change_pct": -1.21,
  "recommendation": "HOLD",
  "confidence": 0.923,
  "live": false
}
```

### **After (Yahoo Finance):**
```json
{
  "ticker": "AAPL",
  "price": 250.45,
  "price_change_pct": 2.34,
  "recommendation": "BUY",
  "confidence": 0.876,
  "live": true,
  "timestamp": "2025-12-08T14:32:15.123456"
}
```

---

## 🔧 Troubleshooting

### **"No data found for ticker"**
```python
# Check if ticker is valid
import yfinance as yf
stock = yf.Ticker('AAPL')
info = stock.info
print(info.keys())  # Should have 'currentPrice'
```

### **Connection timeouts**
```python
# Add timeout and retries
yf.Ticker('AAPL', timeout=10)

# Or use requests library with retries
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
```

### **Rate limiting**
```python
# Add delay between requests
import time

for ticker in tickers:
    data = service.get_live_price_and_data(ticker)
    time.sleep(1)  # 1 second delay
```

---

## ✅ Advantages of Live Integration

✅ **Real-time prices** - Always current market data
✅ **Accurate recommendations** - Based on actual market conditions
✅ **Better alerts** - Can trigger on real price movements
✅ **Suitable for production** - Not just educational
✅ **No manual updates** - Fully automated
✅ **More engaging UI** - Users see live prices they recognize

---

## 🎯 Summary

To implement live Yahoo Finance prices:

1. Create `live_data_service.py` → Fetches live data from Yahoo Finance
2. Update `recommendation_system.py` → Uses live service instead of CSV
3. Update backend service → Same changes as recommendation system
4. Test with live tickers → Verify prices are current
5. Deploy → Push changes to production

This approach gives you **live prices while maintaining the same recommendation algorithm**, with a fallback to CSV if the API fails.
