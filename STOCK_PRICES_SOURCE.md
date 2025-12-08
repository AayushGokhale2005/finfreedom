# Stock Prices Source & Data Flow

## 📍 Where Stock Prices Come From

### **Primary Source: CSV Historical Data Files**

Stock prices in FinFreedom come from **pre-calculated historical CSV files** stored locally in the project:

```
📁 finfreedom_algo/training_data/
├── AAPL_historical_data.csv
├── MSFT_historical_data.csv
├── GOOGL_historical_data.csv
├── AMZN_historical_data.csv
├── TSLA_historical_data.csv
├── META_historical_data.csv
├── NVDA_historical_data.csv
├── JPM_historical_data.csv
├── V_historical_data.csv
├── MA_historical_data.csv
├── WMT_historical_data.csv
├── PG_historical_data.csv
├── JNJ_historical_data.csv
├── BAC_historical_data.csv
└── HD_historical_data.csv
```

Each CSV file contains historical stock data with columns:
- **Date**: Trading date
- **Open**: Opening price
- **High**: Highest price of the day
- **Low**: Lowest price of the day
- **Close**: Closing price ← **THIS IS WHAT WE USE** 💰
- **Volume**: Trading volume
- **RSI**: Relative Strength Index
- **MACD**: MACD indicator
- **Signal**: MACD Signal line
- **Price_Change**: Daily price change %
- **BB_upper/BB_middle/BB_lower**: Bollinger Bands
- **SMA_20/SMA_50/SMA_200**: Simple Moving Averages

---

## 🔄 Data Flow: CSV → API → Frontend

```
CSV File
│
├─ AAPL_historical_data.csv
│  └─ Latest Row: {
│     Date: '2024-12-06',
│     Close: 280.70,        ← STOCK PRICE
│     Price_Change: -1.21,
│     RSI: 77.5,
│     MACD: 5.29,
│     ...
│  }
│
↓ (read by)
│
MLRecommendationService.get_latest_data(ticker)
│
├─ Reads CSV file
├─ Gets last row (most recent data)
├─ Extracts: Close, Price_Change, RSI, MACD, etc.
│
↓ (processed by)
│
MLRecommendationService.generate_recommendation(ticker)
│
├─ Analyzes technical indicators
├─ Generates BUY/SELL/HOLD signal
├─ Calculates confidence
├─ Extracts price:
│  └─ price = round(float(latest_data.get('Close', 0)), 2)
│  └─ price_change_pct = round(float(latest_data.get('Price_Change', 0)), 2)
│
↓ (returns)
│
API Response (JSON)
│
{
  "ticker": "AAPL",
  "price": 280.70,           ← From CSV Close column
  "price_change_pct": -1.21,  ← From CSV Price_Change column
  "recommendation": "HOLD",
  "confidence": 0.923,
  "signal_breakdown": {...}
}
│
↓ (sent to)
│
Frontend React Components
│
├─ StockPriceCard displays price
├─ Stock detail page shows price & change
├─ Dashboard shows price ticker
```

---

## 📊 Exact Code Implementation

### **1. Core Algorithm (finfreedom_algo/recommendation_system.py)**

```python
def get_latest_data(self, ticker: str):
    '''Get the latest row of data for a ticker'''
    foldername = 'training_data'
    filename = f'{ticker}_historical_data.csv'
    fullpath = os.path.join(foldername, filename)
    
    df = pd.read_csv(fullpath)
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df = df.dropna(subset=['Close'])
    
    return df.iloc[-1]  # Return LATEST ROW (most recent data)

def generate_recommendation(self, ticker: str):
    latest_data = self.get_latest_data(ticker)  # ← Gets latest row
    
    # ... indicator analysis ...
    
    return {
        'ticker': ticker,
        'recommendation': final_recommendation,
        'confidence': round(confidence, 3),
        'signal_breakdown': {...},
        'price': round(float(latest_data.get('Close', 0)), 2),  # ← PRICE HERE
        'price_change_pct': round(float(latest_data.get('Price_Change', 0)), 2)
    }
```

### **2. Backend Service (backend/app/services/recommendation_service.py)**

```python
def get_latest_data(self, ticker: str) -> Optional[pd.Series]:
    '''Get the latest row of data for a ticker'''
    filename = f'{ticker}_historical_data.csv'
    fullpath = os.path.join(self.data_path, filename)
    
    df = pd.read_csv(fullpath)
    df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
    df = df.dropna(subset=['Close'])
    
    return df.iloc[-1]  # Return latest row

def generate_recommendation(self, ticker: str) -> Dict:
    latest_data = self.get_latest_data(ticker)  # ← Gets latest row
    
    # ... indicator analysis ...
    
    result = {
        'ticker': ticker,
        'recommendation': final_recommendation,
        'confidence': round(confidence, 3),
        'signal_breakdown': {...},
        'price': round(float(latest_data.get('Close', 0)), 2),  # ← PRICE HERE
        'price_change_pct': round(float(latest_data.get('Price_Change', 0)), 2)
    }
    self._recommendation_cache[ticker] = result
    return result
```

### **3. API Endpoint (backend/app/routes/stocks.py)**

```python
@router.get("/stocks/{ticker}/recommendations")
async def get_stock_recommendation(ticker: str):
    """Get stock recommendation with price"""
    service = MLRecommendationService()
    recommendation = service.generate_recommendation(ticker)
    return recommendation  # Returns with price from CSV
```

### **4. Frontend Display (frontend/src/components/StockPriceCard.tsx)**

```typescript
interface StockPriceCardProps {
  ticker: string;
  price: number;        // ← From API response
  priceChangePercent: number;
  recommendation: string;
  confidence: number;
}

export default function StockPriceCard({
  ticker,
  price,              // ← CSV Close value
  priceChangePercent, // ← CSV Price_Change value
  recommendation,
  confidence
}: StockPriceCardProps) {
  return (
    <div>
      <div className="text-3xl font-bold text-white">
        ${price}  {/* Display price from CSV */}
      </div>
      <div className={priceChangePercent >= 0 ? 'text-green-400' : 'text-red-400'}>
        {priceChangePercent > 0 ? '+' : ''}{priceChangePercent}%
      </div>
    </div>
  );
}
```

---

## 🗂️ CSV File Structure Example

### AAPL_historical_data.csv (Last Few Rows):

```csv
Date,Open,High,Low,Close,Volume,RSI,MACD,Signal,Price_Change,BB_upper,BB_middle,BB_lower,SMA_20,SMA_50,SMA_200
2024-12-04,285.50,286.20,283.50,284.80,42568900,72.3,6.12,1.98,-0.85,290.45,283.75,277.05,283.20,281.50,275.60
2024-12-05,284.50,285.10,282.90,285.10,39482100,73.1,5.92,1.75,+0.30,291.20,284.15,277.10,284.10,282.30,276.20
2024-12-06,285.20,286.80,284.50,286.70,45628900,70.5,6.45,2.10,+0.95,292.50,285.10,277.70,285.50,283.20,277.10
2024-12-06,282.45,283.20,281.10,280.70,45628900,77.5,5.29,1.23,-1.21,289.80,283.90,278.00,283.80,282.50,277.80
                                       ↑                                    ↑
                                     Most Recent                          ← Extracted by:
                                     (df.iloc[-1])                      latest_data.get('Close', 0)
```

When `get_latest_data('AAPL')` is called:
1. Reads AAPL_historical_data.csv
2. Gets last row (index -1)
3. Extracts Close = 280.70
4. Returns as pandas Series

---

## 🕐 When Prices Update

**Current Implementation:**
- Prices are **static** from the historical CSV files
- No real-time updates
- Data reflects the **most recent trading day** in each CSV file (typically previous day's close)

**To Update Prices (Future Enhancement):**
Would need to:
1. Fetch real-time prices from Yahoo Finance API (or similar)
2. Update CSV files daily with new data
3. Or fetch prices on-demand from external API

**Current Approach (Recommended for Learning):**
- Uses historical data for consistency
- No API rate limits
- Great for backtesting and analysis
- Perfect for the FinFreedom algorithm prototype

---

## 📈 Example Data Flow: TSLA

```
Input: User searches for "TSLA"
  ↓
Frontend calls: GET /api/stocks/TSLA/recommendations
  ↓
Backend calls: MLRecommendationService.generate_recommendation('TSLA')
  ↓
Service reads: /Projects/FinFreedom/finfreedom_algo/training_data/TSLA_historical_data.csv
  ↓
Gets latest row:
  {
    Date: '2024-12-06',
    Close: 454.53,      ← THE PRICE
    Price_Change: 1.74, ← THE CHANGE
    RSI: 72.1,
    MACD: 3.45,
    BB_upper: 465.20,
    BB_lower: 443.80,
    ...
  }
  ↓
Analyzes indicators:
  - RSI 72.1 → SELL signal
  - MACD 3.45 → BUY signal
  - Bollinger Bands → SELL signal
  - Moving Averages → HOLD signal
  ↓
Calculates recommendation:
  buy_score = 0.25, sell_score = 0.50
  Recommendation = HOLD, Confidence = 0.868
  ↓
Returns JSON response:
  {
    "ticker": "TSLA",
    "price": 454.53,         ← From CSV
    "price_change_pct": 1.74, ← From CSV
    "recommendation": "HOLD",
    "confidence": 0.868,
    "signal_breakdown": {
      "RSI": {"signal": "SELL", "value": 72.1},
      "MACD": {"signal": "BUY", "value": 3.45},
      "Bollinger_Bands": {"signal": "SELL"},
      "Moving_Averages": {"signal": "HOLD"}
    }
  }
  ↓
Frontend receives JSON and displays:
  - Price: $454.53
  - Change: +1.74%
  - Recommendation: HOLD
  - Confidence: 86.8%
  - All indicator signals
```

---

## 🔑 Key Points

✅ **Source**: Historical CSV files in `finfreedom_algo/training_data/`

✅ **Column Used**: `Close` column (closing price)

✅ **Timing**: Latest row in CSV file (most recent trading data)

✅ **Format**: Rounded to 2 decimal places for USD display

✅ **No External API**: Uses local CSV data (no API calls needed)

✅ **Coverage**: 15 stocks with full historical data

✅ **Consistency**: Same data used for indicator calculations and price display

✅ **Reliability**: Deterministic results (same input = same output)

---

## 📊 Available Stocks & Latest Prices

The system includes historical data for these 15 stocks:

| Stock | Data File | Latest Price (from CSV) |
|-------|-----------|------------------------|
| AAPL | AAPL_historical_data.csv | $280.70 |
| MSFT | MSFT_historical_data.csv | $480.84 |
| GOOGL | GOOGL_historical_data.csv | $317.62 |
| AMZN | AMZN_historical_data.csv | $229.11 |
| TSLA | TSLA_historical_data.csv | $454.53 |
| META | META_historical_data.csv | $358.96 |
| NVDA | NVDA_historical_data.csv | $183.38 |
| JPM | JPM_historical_data.csv | $248.75 |
| V | V_historical_data.csv | $315.42 |
| MA | MA_historical_data.csv | $687.50 |
| WMT | WMT_historical_data.csv | $92.48 |
| PG | PG_historical_data.csv | $174.83 |
| JNJ | JNJ_historical_data.csv | $161.25 |
| BAC | BAC_historical_data.csv | $41.90 |
| HD | HD_historical_data.csv | $408.74 |

---

## Conclusion

**Stock prices in FinFreedom come from historical CSV files stored locally**, specifically from the **"Close" column** of each stock's CSV file. The most recent row in each CSV contains the latest available price data, which is extracted and displayed to users across the dashboard and detail pages.

This approach provides:
- ✅ **No external dependencies** (no API keys needed)
- ✅ **Consistent data** (same for all calculations)
- ✅ **Fast responses** (local file reads)
- ✅ **Perfect for learning** (clear data source)

To use real-time prices, you would need to integrate an external API (like Yahoo Finance) and update the CSV files or fetch prices on-demand.
