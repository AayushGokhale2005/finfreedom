# Stock Price Display - Quick Reference

## What's New on the Dashboard

### 1. Market Overview Section (Top of Dashboard)
```
📈 Market Overview
┌─────────────┬─────────────┬─────────────┬─────────────┬─────────────┐
│   AAPL      │   MSFT      │   GOOGL     │   TSLA      │   META      │
│ $280.70     │ $425.30     │ $142.50     │ $250.80     │ $485.20     │
│ 🔴 -1.21%   │ 🟢 +2.45%   │ 🟢 +0.85%   │ 🔴 -3.10%   │ 🟢 +1.50%   │
│ BUY 52%     │ HOLD 60%    │ BUY 48%     │ HOLD 55%    │ BUY 50%     │
└─────────────┴─────────────┴─────────────┴─────────────┴─────────────┘
```

### 2. AI-Powered Recommendations Section
Each recommendation card shows:
- **Stock Ticker** (AAPL, MSFT, etc.) - Large, bold header
- **Recommendation Badge** - Color-coded (Green=BUY, Red=SELL, Gray=HOLD)
- **Large Price Display** - In blue gradient background ($280.70)
- **Price Change** - With color-coded arrow and percentage (+2.45%)
- **Confidence & Signal Strength** - Visual progress bars
- **Technical Signals** - Individual indicator signals (RSI, MACD, BB, SMA)

## How to Use

### View Current Stock Prices
1. Open the Dashboard
2. Look at "Market Overview" section for quick price check
3. Check the color of the price:
   - 🟢 Green = Price went up
   - 🔴 Red = Price went down

### Get Stock Recommendations
1. Scroll to "AI-Powered Recommendations" section
2. Read the recommendation badge color:
   - 🟢 BUY = Good buying opportunity
   - 🔴 SELL = Consider selling
   - ⚫ HOLD = Wait for better signal
3. Check confidence % for signal strength

### Understand the Signals
Each stock shows 4 technical indicators:
- **RSI** - Overbought/Oversold indicator
- **MACD** - Momentum indicator
- **Bollinger Bands** - Volatility indicator
- **Moving Averages** - Trend indicator

### Search for a Stock
1. Use the search box in the dashboard
2. Enter ticker symbol (AAPL, TSLA, etc.)
3. View recommendation and current price for that stock

## Data Source

All stock prices and analysis come from:
- **Price Data:** Historical stock data files (CSV format)
- **Technical Indicators:** Calculated from Open, High, Low, Close prices
- **Recommendations:** ML model analyzing multiple technical signals
- **Update Frequency:** Data refreshes when you load the page

## Color Guide

### Prices
- 🟢 **Green** = Price increased (positive change)
- 🔴 **Red** = Price decreased (negative change)
- Gray = No significant change

### Recommendations
- 🟢 **Green (BUY)** = Strong buy signal detected
- 🔴 **Red (SELL)** = Strong sell signal detected
- ⚫ **Gray (HOLD)** = Mixed signals, wait for clarity

### Signal Bars
- Shows confidence level (0-100%)
- Higher bar = Stronger signal
- Color matches recommendation type

## Example Card Breakdown

```
┌──────────────────────────────────────────────────┐
│ AAPL                              🟢 +1.21%     │
│ BUY                                              │
├──────────────────────────────────────────────────┤
│ Current Price                                    │
│ $280.70                                          │
├──────────────────────────────────────────────────┤
│ Confidence: 85%       Signal: [████████░░] 85%   │
├──────────────────────────────────────────────────┤
│ Technical Signals:                               │
│ RSI: BUY  │ MACD: BUY  │ BB: SELL  │ SMA: BUY   │
└──────────────────────────────────────────────────┘
```

## Tips

1. **For Beginners:** Focus on the recommendation badge (BUY/SELL/HOLD) and confidence level
2. **For Experienced Traders:** Check individual technical signals for detailed analysis
3. **Regular Checking:** Come back to dashboard regularly for updated analysis
4. **Multiple Signals:** Better decisions when multiple signals agree
5. **Use With Research:** Combine with your own research before making trades

## Architecture

```
Terminal/Backend (Python ML)
    ↓ Analyzes stock data
    ↓ Calculates indicators
    ↓ Generates recommendations
    ↓
API Endpoint (FastAPI)
    ↓ Returns JSON with prices
    ↓
Dashboard (Next.js React)
    ↓ Displays StockPriceCard components
    ↓
User sees prices with formatting
```
