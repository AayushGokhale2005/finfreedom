# Dashboard Stock Price Display - Visual Guide

## Dashboard Layout

```
┌─────────────────────────────────────────────────────────────┐
│ Welcome back, user!                                         │
│ Track your investments and discover new opportunities      │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ 📈 MARKET OVERVIEW                                          │
├──────────┬──────────┬──────────┬──────────┬──────────────────┤
│  AAPL    │  MSFT    │  GOOGL   │  AMZN    │  TSLA           │
│ $280.70  │ $480.84  │ $317.62  │ $196.42  │ $258.50         │
│ 🔴 -1.21%│ 🟢 +0.65%│ 🔴 -0.63%│ 🟢 +1.23%│ 🔴 -2.10%      │
│ HOLD     │ HOLD     │ HOLD     │ BUY      │ SELL            │
└──────────┴──────────┴──────────┴──────────┴──────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ Quick Stats                                                 │
├──────────────────┬──────────────────┬──────────────────────┤
│ Portfolio Value  │ Stocks Tracked   │ Watchlist          │
│ $0.00            │ 0                │ 0                  │
└──────────────────┴──────────────────┴──────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ Search Stocks                                               │
│ [Enter stock symbol...]              [Search]              │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│ 🤖 AI-POWERED RECOMMENDATIONS                  [Refresh]    │
├──────────────────────────────────────┬───────────────────────┤
│ AAPL                  🔴 -1.21%      │ MSFT                  │
│ HOLD                                 │ HOLD                  │
│                                      │                       │
│ Current Price                        │ Current Price         │
│ $280.70                              │ $480.84               │
│                                      │                       │
│ Confidence: 50%   [████░░░░░░] 50%  │ Confidence: 50%       │
│                                      │ [████░░░░░░] 50%      │
│ Technical Signals:                   │                       │
│ RSI: HOLD │ MACD: BUY │ BB: SELL     │ Technical Signals:    │
│ SMA: BUY  │                          │ RSI: HOLD │ MACD: SELL│
│                                      │ BB: HOLD  │ SMA: SELL │
│ [Click to see more details]          │                       │
├──────────────────────────────────────┼───────────────────────┤
│ GOOGL                 🔴 -0.63%      │ AMZN                  │
│ HOLD                                 │ BUY                   │
│ ...                                  │ ...                   │
└──────────────────────────────────────┴───────────────────────┘
```

## Individual Stock Card - Detailed View

```
┌────────────────────────────────────────────┐
│ AAPL                           🔴 -1.21%   │
│ HOLD (Gray Badge)                          │
├────────────────────────────────────────────┤
│                                            │
│  Current Price                             │
│  $280.70                                   │
│  (Blue gradient background)                │
│                                            │
├────────────────────────────────────────────┤
│ Confidence: 50%    │ Signal: [████░░░░]50% │
├────────────────────────────────────────────┤
│ Technical Signals:                         │
│ [RSI: HOLD]  [MACD: BUY]  [BB: SELL]      │
│ [SMA: BUY]                                 │
│                                            │
│ Click → Details page                       │
└────────────────────────────────────────────┘
```

## Market Overview - Compact Ticker

```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│   AAPL      │  │   MSFT      │  │   GOOGL     │
│  $280.70    │  │  $480.84    │  │  $317.62    │
│ 🔴 -1.21%   │  │ 🟢 +0.65%   │  │ 🔴 -0.63%   │
│  HOLD       │  │  HOLD       │  │  HOLD       │
│  50% conf   │  │  50% conf   │  │  50% conf   │
└─────────────┘  └─────────────┘  └─────────────┘
```

## Color Scheme

### Recommendation Badges
- 🟢 **BUY** - Green background (bg-green-100, text-green-800)
- 🔴 **SELL** - Red background (bg-red-100, text-red-800)
- ⚫ **HOLD** - Gray background (bg-gray-100, text-gray-800)

### Price Changes
- 🟢 **Green** - Price increased (text-green-600)
- 🔴 **Red** - Price decreased (text-red-600)

### Signal Strength
- Shows as progress bar filled to confidence percentage
- Color matches recommendation type
- 0-100% scale

## Information Displayed

### Per Stock Card:
1. **Ticker Symbol** - Large bold text (AAPL, MSFT, etc.)
2. **Recommendation Badge** - Color-coded (BUY/SELL/HOLD)
3. **Price Change** - Percentage with arrow (↑ or ↓)
4. **Current Price** - Large, bold number with $ sign
5. **Confidence Score** - Percentage and visual bar
6. **Technical Signals** - 4 indicators (RSI, MACD, BB, SMA)

## Responsive Behavior

### Desktop (1024px+)
- Market Overview: 5 stocks in a row
- Recommendations: 2-column grid
- Full detail cards visible

### Tablet (768px-1023px)
- Market Overview: 3 stocks in a row
- Recommendations: 1 column
- Scaled appropriately

### Mobile (<768px)
- Market Overview: 2 stocks in a row
- Recommendations: Full width
- Touch-friendly spacing

## Interaction

1. **Hover over stock card**: Shadow increases, border color changes to blue
2. **Click on stock card**: Navigate to `/stock/[symbol]` detail page
3. **Click Refresh button**: Re-fetch latest recommendations
4. **Search box**: Find specific stocks by symbol

## Data Sources

- **Prices**: From historical CSV data files in `finfreedom_algo/training_data/`
- **Technical Indicators**: Calculated from OHLC data (RSI, MACD, Bollinger Bands, SMA)
- **Recommendations**: ML model analyzing all 4 indicators
- **Updates**: Fresh analysis when API is called (cached for 15 minutes)

## Example Stock Data

```
AAPL: $280.70 (Down 1.21%)
- RSI: 61.27 (HOLD)
- MACD: 5.2917 (BUY)
- Bollinger Bands: SELL
- Moving Averages: BUY
- Recommendation: HOLD (Mixed signals)
- Confidence: 50%

MSFT: $480.84 (Up 0.65%)
- RSI: 37.75 (HOLD)
- MACD: -7.9904 (SELL)
- Bollinger Bands: HOLD
- Moving Averages: SELL
- Recommendation: HOLD (Bearish bias)
- Confidence: 50%

GOOGL: $317.62 (Down 0.63%)
- RSI: 76.69 (SELL - Overbought)
- MACD: 13.8453 (BUY)
- Bollinger Bands: HOLD
- Moving Averages: BUY
- Recommendation: HOLD (Conflicting signals)
- Confidence: 50%
```

---

**Ready to use!** Stock prices are now displayed on your dashboard with professional formatting and real-time analysis.
