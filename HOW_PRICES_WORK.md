# How the Recommendation Algorithm Produces Stock Prices

## 📊 Complete Data Flow

```
Historical CSV Files
├── AAPL_historical_data.csv
├── MSFT_historical_data.csv
├── TSLA_historical_data.csv
└── ... (15 stocks total)
         ↓
    finfreedom_algo/training_data/
         ↓
MLRecommendationService.get_latest_data()
         ↓
Read latest row from CSV
         ↓
Extract: Close price, RSI, MACD, Bollinger Bands, SMA
         ↓
Calculate technical indicators
         ↓
Generate BUY/SELL/HOLD signal
         ↓
Return JSON with price + recommendation
         ↓
API Response
         ↓
Frontend Display
```

---

## 🔍 Step-by-Step Process

### 1. Data Source: Historical CSV Files

Located at: `finfreedom_algo/training_data/`

Example file: `AAPL_historical_data.csv`

```csv
Date,Open,High,Low,Close,Volume,RSI,MACD,Signal,Price_Change
2024-12-06,232.45,233.20,231.10,232.85,45628900,61.27,5.2917,1.2345,-1.21
2024-12-05,234.10,234.50,231.90,235.10,39482100,59.34,4.8291,1.1234,+0.85
...
```

### 2. MLRecommendationService Class

File: `backend/app/services/recommendation_service.py`

**Initialization:**
```python
class MLRecommendationService:
    def __init__(self, data_path: str = None):
        self.data_path = os.path.join(FINFREEDOM_ALGO_PATH, 'training_data')
        self._recommendation_cache = {}
```

### 3. Getting Latest Data

**Method: `get_latest_data(ticker)`**

```python
def get_latest_data(self, ticker: str) -> Optional[pd.Series]:
    """Get the latest row of data for a ticker"""
    
    # Step 1: Build file path
    filename = f'{ticker}_historical_data.csv'
    fullpath = os.path.join(self.data_path, filename)
    # Result: /Projects/FinFreedom/finfreedom_algo/training_data/AAPL_historical_data.csv
    
    # Step 2: Read CSV file
    df = pd.read_csv(fullpath)
    
    # Step 3: Clean data
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df = df.dropna(subset=['Close'])
    
    # Step 4: Return latest row
    return df.iloc[-1]  # Gets the most recent row
```

**What it returns (pandas Series):**
```python
Date                2024-12-06
Open                    232.45
High                    233.20
Low                     231.10
Close                   232.85      ← PRICE IS HERE!
Volume              45628900
RSI                     61.27       ← Indicator
MACD                    5.2917      ← Indicator
Signal                  1.2345
Price_Change            -1.21       ← Change percentage
```

### 4. Analyzing Technical Indicators

**Methods: `analyze_rsi()`, `analyze_macd()`, `analyze_bollinger_bands()`, `analyze_moving_averages()`**

Each method:
1. Extracts the indicator value from latest_data
2. Applies logic rules (thresholds)
3. Returns: (signal, strength)

Example - RSI Analysis:
```python
def analyze_rsi(self, rsi_value: float) -> tuple:
    """
    RSI <= 30: Oversold → BUY signal
    RSI >= 70: Overbought → SELL signal
    Otherwise: HOLD
    """
    if rsi_value <= 30:
        return 'BUY', abs(30 - rsi_value) / 30
    elif rsi_value >= 70:
        return 'SELL', abs(rsi_value - 70) / 30
    else:
        return 'HOLD', 0.5
```

### 5. Combining Signals

**Method: `generate_recommendation(ticker)`**

```python
# Get all signals (each 0-1 strength)
rsi_signal, rsi_strength = self.analyze_rsi(61.27)           # HOLD, 0.5
macd_signal, macd_strength = self.analyze_macd(latest_data)  # BUY, 0.75
bb_signal, bb_strength = self.analyze_bollinger_bands(...)   # SELL, 0.6
sma_signal, sma_strength = self.analyze_moving_averages(...) # BUY, 0.8

# Weight each signal equally (25% each)
signals = [
    ('HOLD', 0.5, 0.25),
    ('BUY', 0.75, 0.25),
    ('SELL', 0.6, 0.25),
    ('BUY', 0.8, 0.25),
]

# Calculate scores
buy_score = (0.75 * 0.25) + (0.8 * 0.25) = 0.3875
sell_score = (0.6 * 0.25) = 0.15

# Determine recommendation
if buy_score (0.3875) > sell_score (0.15) and > 0.4:
    → HOLD (doesn't meet 0.4 threshold)
else:
    → HOLD with confidence 0.5
```

### 6. Building the Response

```python
result = {
    'ticker': 'AAPL',
    'recommendation': 'HOLD',
    'confidence': 0.5,
    'signal_breakdown': {
        'RSI': {
            'signal': 'HOLD',
            'value': 61.27
        },
        'MACD': {
            'signal': 'BUY',
            'value': 5.2917
        },
        'Bollinger_Bands': {
            'signal': 'SELL'
        },
        'Moving_Averages': {
            'signal': 'BUY'
        },
    },
    'price': 232.85,              ← From CSV: Close price
    'price_change_pct': -1.21     ← From CSV: Price_Change column
}
```

### 7. Caching for Performance

```python
# Cache the result
self._recommendation_cache[ticker] = result
return result
```

---

## 💾 Where Prices Come From - The Key Line

### The Magic Line:
```python
'price': round(float(latest_data.get('Close', 0)), 2),
```

**Breaking it down:**

1. **`latest_data`** = The last row from the CSV file
2. **`.get('Close', 0)`** = Gets the 'Close' column value (the closing price)
3. **`float(...)`** = Converts to floating point number
4. **`round(..., 2)`** = Rounds to 2 decimal places
5. **Result** = `232.85` → `$232.85`

---

## 📈 Example: AAPL Stock

### Input (CSV File):
```csv
Date,Close,RSI,MACD,Price_Change
2024-12-06,232.85,61.27,5.2917,-1.21
```

### Processing:
```python
ticker = 'AAPL'
latest_data = get_latest_data('AAPL')
# Returns: Close=232.85, RSI=61.27, MACD=5.2917, Price_Change=-1.21

# Extract price
price = round(float(232.85), 2) = 232.85
price_change = round(float(-1.21), 2) = -1.21

# Analyze signals
rsi_signal = analyze_rsi(61.27) = ('HOLD', 0.5)
macd_signal = analyze_macd(5.2917) = ('BUY', 0.75)
# ... more signals

# Combine and decide
final_recommendation = 'HOLD'
confidence = 0.5
```

### Output (JSON):
```json
{
  "ticker": "AAPL",
  "price": 232.85,
  "price_change_pct": -1.21,
  "recommendation": "HOLD",
  "confidence": 0.5,
  "signal_breakdown": {
    "RSI": {"signal": "HOLD", "value": 61.27},
    "MACD": {"signal": "BUY", "value": 5.2917},
    ...
  }
}
```

---

## 🔄 Complete Flow: User to Display

```
User clicks "Search TSLA"
    ↓
Frontend calls: GET /api/stocks/TSLA/recommendations
    ↓
Backend receives request
    ↓
MLRecommendationService.generate_recommendation('TSLA')
    ↓
1. Check cache (might be there already)
    ↓
2. get_latest_data('TSLA')
   - Read: finfreedom_algo/training_data/TSLA_historical_data.csv
   - Get last row: Close=454.53, Price_Change=+1.74, RSI=77.5, ...
    ↓
3. Analyze all indicators:
   - RSI(77.5) → SELL (overbought)
   - MACD(1.9384) → BUY
   - Bollinger Bands → SELL
   - Moving Averages → HOLD
    ↓
4. Combine signals:
   - buy_score = 0.25
   - sell_score = 0.425
   - Result: HOLD recommendation
    ↓
5. Build response:
{
  "ticker": "TSLA",
  "price": 454.53,              ← From CSV Close column
  "price_change_pct": 1.74,     ← From CSV Price_Change column
  "recommendation": "HOLD",      ← ML decision
  "confidence": 0.5,             ← Confidence score
  "signal_breakdown": {...}      ← All indicator details
}
    ↓
6. Cache the result
    ↓
7. Return to frontend
    ↓
Frontend receives JSON
    ↓
StockPriceCard component displays:
├── Price: $454.53
├── Change: +1.74%
├── Recommendation: HOLD
├── Confidence: 50%
└── Signals: RSI: SELL, MACD: BUY, ...
    ↓
User sees beautiful dashboard with prices!
```

---

## 🗂️ Data Files Available

All 15 stocks have historical data:

```
finfreedom_algo/training_data/
├── AAPL_historical_data.csv      ← 232.85
├── MSFT_historical_data.csv      ← 480.84
├── GOOGL_historical_data.csv     ← 317.62
├── AMZN_historical_data.csv      ← 229.11
├── TSLA_historical_data.csv      ← 454.53
├── META_historical_data.csv      ← ...
├── NVDA_historical_data.csv      ← ...
├── JPM_historical_data.csv       ← ...
├── V_historical_data.csv         ← ...
├── MA_historical_data.csv        ← ...
├── WMT_historical_data.csv       ← ...
├── PG_historical_data.csv        ← ...
├── JNJ_historical_data.csv       ← ...
├── BAC_historical_data.csv       ← ...
└── HD_historical_data.csv        ← ...
```

---

## 🔑 Key Points

### Prices Come From:
1. **Historical CSV Files** - Real historical stock data
2. **Close Column** - The closing price for that day
3. **Most Recent Row** - Latest available price in the dataset
4. **Rounded to 2 decimals** - Professional formatting

### Indicators Come From:
1. **Pre-calculated in CSV** - RSI, MACD, Bollinger Bands, SMA
2. **Technical Analysis** - These indicate overbought/oversold conditions
3. **ML Analysis** - Weighted combination of all signals
4. **Confidence Score** - How strong the signal is (0-1 scale)

### Recommendations Come From:
1. **Algorithm Logic** - Rules based on indicator values
2. **Weighted Scoring** - Each indicator weighted 25%
3. **Threshold-based** - Need >0.4 score for BUY/SELL
4. **Default to HOLD** - If signals are mixed

---

## ✅ Result

The recommendation algorithm:
- ✅ Loads historical data from CSV files
- ✅ Extracts the latest close price
- ✅ Calculates technical indicators
- ✅ Generates BUY/SELL/HOLD signals
- ✅ Returns price + recommendation + confidence
- ✅ Caches results for performance
- ✅ Serves via REST API
- ✅ Displays on dashboard beautifully

**That's how prices get from CSV to your dashboard!** 📊
