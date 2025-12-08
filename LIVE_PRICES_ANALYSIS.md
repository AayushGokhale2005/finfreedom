# Are Stock Prices Updated Live?

## 🔴 Short Answer: **NO, Prices Are NOT Live**

The stock prices displayed in FinFreedom are **NOT real-time live prices**. They come from **pre-calculated historical CSV files** that are static and don't update automatically.

---

## 📊 Current Price Data Flow

### **For Recommendations (Primary):**
```
Historical CSV Files (static)
    ↓
get_latest_data(ticker) reads CSV
    ↓
Gets the LAST ROW (previous trading day)
    ↓
Returns Close price from that row
    ↓
Example: AAPL Close = $280.70 (from Dec 6, 2024)
```

### **For Company Info (Secondary):**
```
Yahoo Finance API (yfinance)
    ↓
get_stock_info(symbol) called
    ↓
Cached for 5 minutes
    ↓
Returns currentPrice from API
    ↓
Example: AAPL currentPrice = $280.70 (could be live, but cached)
```

---

## 🔍 Data Sources Breakdown

### **Recommendation Data (Stock Detail Page)**
- **Source**: Historical CSV files in `finfreedom_algo/training_data/`
- **Update Frequency**: Manual (requires CSV file updates)
- **Freshness**: Last trading day
- **Live?**: ❌ **NO - Static historical data**

```python
# Code location: recommendation_service.py
'price': round(float(latest_data.get('Close', 0)), 2),  # From CSV
```

### **Company Info (Stock Detail Page)**
- **Source**: Yahoo Finance API (via yfinance library)
- **Update Frequency**: 5-minute cache TTL
- **Freshness**: Could be live (if API is live), but cached
- **Live?**: ⚠️ **PARTIAL - Uses cached API data**

```python
# Code location: stock_service.py
stock_data = {
    "currentPrice": info.get("currentPrice", info.get("regularMarketPrice", 0)),
    # Cached for 5 minutes
    cache.set(cache_key, stock_data, ttl_seconds=300)
}
```

---

## 📋 Two Different Prices in the App

### **Price #1: From Recommendation Algorithm** ❌ Not Live
```
Location: Stock detail page, all price displays in recommendation
Source: CSV file (historical)
Example code:
  latest_data.get('Close', 0)  # From finfreedom_algo/training_data/*.csv
Update: Manual - requires updating CSV files
Current: ~Dec 6, 2024 data
```

### **Price #2: From Company Info** ⚠️ Partially Live
```
Location: Stock detail page (if displayed)
Source: Yahoo Finance API (yfinance)
Example code:
  info.get("currentPrice", info.get("regularMarketPrice", 0))
Update: 5-minute cache
Current: Potentially live (but cached 5 mins)
```

---

## 🛑 Why Prices Are NOT Live

### **Technical Reasons:**

1. **CSV Files Are Static**
   - Historical data stored in CSV format
   - No automatic update mechanism
   - Would need external job to update daily
   
2. **No Real-Time API Integration**
   - Recommendation system reads from CSV, not API
   - No WebSocket or streaming connections
   - No background jobs updating prices
   
3. **Caching Without Updates**
   - Stock info cached for 5 minutes
   - Cache doesn't refresh automatically
   - Cache TTL doesn't reflect price changes

4. **No Market Data Subscription**
   - No Bloomberg, Reuters, or professional data feed
   - No paid Yahoo Finance API subscription
   - Using free yfinance which has rate limits and delays

### **Example Timeline:**

```
9:30 AM - Market opens with AAPL at $280.00
  ↓
FinFreedom still shows $280.70 (from previous day's CSV)
  ↓
11:30 AM - AAPL moves to $285.00
  ↓
FinFreedom still shows $280.70
  ↓
4:00 PM - Market closes, AAPL at $283.50
  ↓
FinFreedom still shows $280.70 (until CSV is manually updated)
```

---

## 📋 Verification

### **Check Where Prices Come From:**

**Recommendation Prices:**
```bash
# Check the CSV file directly
cat finfreedom_algo/training_data/AAPL_historical_data.csv | tail -1
# Shows: 2024-12-06,282.45,283.20,281.10,280.70,...
#                                              ↑
#                                         Last row = most recent

# This matches the API response
curl http://localhost:8000/api/stocks/AAPL/recommendations
# Returns: "price": 280.70
```

**Recommendation Endpoints:**
```bash
# Get recommendations (uses CSV)
GET /api/stocks/{symbol}/recommendations
  └─ Returns: price from CSV file
  
# Get top recommendations (uses CSV via recommendation_service)
GET /api/recommendations/top
  └─ Returns: prices from CSV files
```

---

## 🔧 How to Get Live Prices (Future Enhancement)

To implement live prices, you would need:

### **Option 1: Scheduled CSV Updates**
```python
# Add background job to update CSVs daily
import schedule
import yfinance as yf

def update_prices_daily():
    for ticker in POPULAR_TICKERS:
        df = yf.download(ticker, progress=False)
        df.to_csv(f'training_data/{ticker}_historical_data.csv')
    print("Prices updated!")

schedule.every().day.at("16:00").do(update_prices_daily)  # After market close
```

**Pros:** Simple, historical data preserved
**Cons:** Only daily updates, not live

### **Option 2: Real-Time API Calls**
```python
# Modify recommendation service to fetch live prices
def get_latest_data(self, ticker):
    # Instead of CSV:
    stock = yf.Ticker(ticker)
    
    # Get live price
    live_data = stock.info
    price = live_data.get('currentPrice')
    
    # Still use CSV for indicators
    df = pd.read_csv(f'{ticker}_historical_data.csv')
    indicators = df.iloc[-1]
    
    return {'price': price, 'RSI': indicators['RSI'], ...}
```

**Pros:** Live prices
**Cons:** Slower, API rate limits, harder to cache

### **Option 3: WebSocket Streaming** (Most Complex)
```python
# Real-time price streaming
from alpaca.data.live import StockDataStream

async def stream_prices(symbols):
    stream = StockDataStream('YOUR_API_KEY')
    
    async def quote_handler(quote):
        # Update price in real-time
        update_price_cache(quote.symbol, quote.ask_price)
    
    stream.subscribe_quotes(quote_handler, symbols)
    await stream.run()
```

**Pros:** True real-time
**Cons:** Requires paid API, complex WebSocket handling, expensive

---

## 📊 Current Implementation Summary

| Feature | Data Source | Update Frequency | Live? |
|---------|------------|-----------------|-------|
| Recommendation Price | CSV File | Manual | ❌ No |
| Recommendation Signals (RSI, MACD, etc.) | CSV File | Manual | ❌ No |
| Company Info | Yahoo Finance API | 5-min cache | ⚠️ Partial |
| Market Cap | Yahoo Finance API | 5-min cache | ⚠️ Partial |
| Sector/Industry | Yahoo Finance API | 5-min cache | ⚠️ Partial |

---

## 💡 Why This Design?

### **Advantages of Current Approach:**
✅ **Consistent Data**: Same prices used for analysis and display
✅ **No API Dependencies**: Works without external API keys
✅ **Fast Responses**: Local CSV reads are instant
✅ **Reproducible**: Same data always produces same results
✅ **Great for Learning**: Clear, educational data flow
✅ **No Rate Limits**: Can test unlimited times

### **Disadvantages:**
❌ **Not Real-Time**: Prices lag by days
❌ **Stale Data**: Market conditions change, recommendations don't
❌ **Manual Updates**: Requires manual CSV updates
❌ **Educational Only**: Not suitable for live trading

---

## 🔌 API Endpoints & Their Data Freshness

### **Recommendation Endpoints** (❌ Not Live)
```
GET /api/stocks/{symbol}/recommendations
  Source: finfreedom_algo/training_data/*.csv
  Freshness: Last trading day (manual update)
  Example: {"price": 280.70, "recommendation": "HOLD"}

GET /api/recommendations/top
  Source: finfreedom_algo/training_data/*.csv
  Freshness: Last trading day (manual update)
  Example: [{"price": 280.70, ...}, ...]
```

### **Stock Info Endpoints** (⚠️ Partially Live, Cached)
```
GET /viewstock/{symbol}
  Source: Yahoo Finance API (yfinance)
  Freshness: Cached for 5 minutes
  Example: {"currentPrice": 285.50, ...}

GET /stocks/{symbol}/history
  Source: Yahoo Finance API (yfinance)
  Freshness: Real-time (on API call)
  Example: [{"date": "2024-12-06", "close": 280.70}, ...]

GET /stocks/{symbol}/metrics
  Source: Calculated from historical data
  Freshness: Manual/static
```

---

## ⚡ Current Cache Settings

```python
# Stock info cached for 5 minutes
cache.set(cache_key, stock_data, ttl_seconds=300)

# Top recommendations cached for 15 minutes
cache.set(cache_key, result, ttl_seconds=900)

# Recommendation results NOT cached (calculated on demand)
# But CSV files are static/manual update
```

---

## 🎯 Conclusion

**Prices are NOT live in FinFreedom:**

- ✅ **Recommendation prices** come from static CSV files (last trading day)
- ⚠️ **Company info prices** come from Yahoo Finance API (5-min cache)
- ❌ **No real-time updates** at market speed
- ❌ **No WebSocket streaming** or live data feeds
- ❌ **No automatic price updates** (manual CSV update required)

**This is intentional by design:**
- Provides consistent, reproducible results for learning
- Avoids API rate limits and dependencies
- Perfect for educational purposes and backtesting
- Not suitable for live trading without modifications

To implement live prices, you would need to add a real-time data source (Yahoo Finance API, Alpaca, etc.) with streaming or polling mechanisms.
