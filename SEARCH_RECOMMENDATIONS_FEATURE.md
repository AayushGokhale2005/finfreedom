# Search with AI Recommendations Feature

## Overview
The dashboard search feature has been enhanced to display AI-powered stock recommendations when users search for stocks.

## How It Works

### 1. **User Searches for a Stock**
- User types a stock symbol or name (e.g., "AAPL", "Apple")
- User clicks "Search" or presses Enter

### 2. **Backend Processes Search**
- Backend searches for matching stocks
- For the first result, it fetches ML recommendations from the algorithm

### 3. **Frontend Displays Results with Recommendations**
- Shows stock symbol and name
- Displays recommendation (BUY/SELL/HOLD) with color coding:
  - 🟢 Green: BUY
  - 🔴 Red: SELL
  - ⚫ Gray: HOLD
- Shows confidence percentage (0-100%)
- User can click to see full details

## Frontend Changes

### File: `frontend/src/app/dashboard/page.tsx`

#### 1. Enhanced `handleSearch` Function
```typescript
const handleSearch = async () => {
  // ... search for stocks
  // Then fetch recommendations for first result
  if (response.data.length > 0) {
    const firstStock = response.data[0];
    try {
      const recResponse = await axios.get(
        `${API_URL}/api/stocks/${firstStock.symbol}/recommendations`
      );
      // Add recommendation data to results
      response.data[0].recommendation = recResponse.data.recommendation;
      response.data[0].confidence = recResponse.data.confidence;
      response.data[0].signal_breakdown = recResponse.data.signal_breakdown;
    }
  }
};
```

#### 2. Updated Search Results Display
Shows:
- Stock symbol
- Recommendation badge (BUY/SELL/HOLD)
- Company name
- Confidence percentage
- Styled color coding based on recommendation type

## Backend Endpoints Used

### 1. `/api/stocks/search`
- Searches for stocks by symbol or name
- Returns: List of matching stocks

### 2. `/api/stocks/{symbol}/recommendations`
- Gets ML-powered recommendation for a stock
- Returns: 
  ```json
  {
    "symbol": "AAPL",
    "recommendation": "BUY",
    "confidence": 0.75,
    "signal_breakdown": {
      "RSI": {"signal": "BUY"},
      "MACD": {"signal": "BUY"},
      "Bollinger_Bands": {"signal": "HOLD"},
      "Moving_Averages": {"signal": "BUY"}
    }
  }
  ```

## ML Algorithm Details

The recommendation system analyzes four key technical indicators:

### 1. **RSI (Relative Strength Index)** - 25% weight
- Measures momentum (0-100)
- < 30: BUY signal (oversold)
- > 70: SELL signal (overbought)
- 30-70: HOLD (neutral)

### 2. **MACD (Moving Average Convergence Divergence)** - 25% weight
- Trend-following momentum indicator
- Positive: BUY signal
- Negative: SELL signal

### 3. **Bollinger Bands** - 25% weight
- Volatility indicator
- Price near lower band: BUY signal
- Price near upper band: SELL signal
- Price in middle: HOLD

### 4. **Moving Averages (SMA 20/50/200)** - 25% weight
- Trend analysis
- 20 > 50 > 200: Uptrend (BUY)
- 20 < 50 < 200: Downtrend (SELL)

## Example Usage

### Step 1: User searches for "Apple"
```
Input: Search query = "apple"
```

### Step 2: Search Results Show
```
AAPL 🟢 BUY
Apple Inc.
Confidence: 75%
```

### Step 3: User clicks to view details
- Navigates to `/stock/AAPL`
- See full technical analysis
- View detailed signals from each indicator

## Testing the Feature

### Test in Terminal:
```bash
# 1. Start the app
cd /Users/shivendhruv/Projects/FinFreedom
npm run dev  # frontend
python main.py  # backend (in another terminal)

# 2. Open http://localhost:3000
# 3. Navigate to Dashboard
# 4. Search for "AAPL"
# 5. See the recommendation appear
```

### Test API Directly:
```bash
# Get search results
curl "http://localhost:8000/api/stocks/search?q=apple&limit=10"

# Get recommendations for AAPL
curl "http://localhost:8000/api/stocks/AAPL/recommendations"
```

## Features Included

✅ Real-time search with autocomplete
✅ AI recommendation display
✅ Color-coded buy/sell/hold signals
✅ Confidence percentage
✅ Technical signal breakdown
✅ Direct navigation to stock details
✅ Error handling (graceful fallbacks)
✅ Responsive design

## Future Enhancements

- [ ] Search history/favorites
- [ ] Custom alerts when recommendations change
- [ ] Portfolio tracking with recommendations
- [ ] Historical recommendation accuracy tracking
- [ ] Advanced filtering by recommendation type
- [ ] Custom watchlists based on recommendations

## Notes

- Recommendations are based on technical analysis only
- No financial advice - for informational purposes
- Consider multiple factors before making investment decisions
- Cache recommendations to avoid rate limiting
- ML model trained on S&P 500 stocks
