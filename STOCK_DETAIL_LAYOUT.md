# Stock Detail Page - UI Structure

```
┌─────────────────────────────────────────────────────────────────────┐
│                        STOCK HEADER                                  │
│  {SYMBOL}  $280.70  ↓1.21%  |  HOLD  |  Confidence: 92.3%           │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│                          MAIN GRID (2-col layout)                            │
├──────────────────────────────────────────────────┬──────────────────────────┤
│                                                   │                          │
│  TECHNICAL INDICATORS                             │  ANALYSIS SUMMARY       │
│  ───────────────────────                         │  ─────────────────────  │
│                                                   │                          │
│  ┌──────────────────────────────────────┐        │  • Data Source:         │
│  │ RSI (Relative Strength Index)        │        │    ML Algorithm         │
│  │ Measures momentum & overbought      │        │                          │
│  │                            SELL ↗   │        │  • Indicators:          │
│  │ Value: 77.5                         │        │    RSI, MACD, BB, MA    │
│  │ "≤30=Buy, ≥70=Sell, 30-70=Neutral"  │        │                          │
│  └──────────────────────────────────────┘        │  • Weighting:           │
│                                                   │    Each: 25%            │
│  ┌──────────────────────────────────────┐        │                          │
│  │ MACD (Moving Avg Convergence Div)   │        │  ───────────────────────│
│  │ Trend-following momentum indicator  │        │                          │
│  │                              BUY ↗  │        │  COMPANY INFO           │
│  │ Value: 5.29                         │        │  ─────────────────────  │
│  │ "MACD > Signal = Bullish"           │        │                          │
│  └──────────────────────────────────────┘        │  Sector:               │
│                                                   │  Technology             │
│  ┌──────────────────────────────────────┐        │                          │
│  │ Bollinger Bands                      │        │  Industry:             │
│  │ Identifies overbought/oversold       │        │  Consumer Electronics  │
│  │                             SELL ↗   │        │                          │
│  │ Price Analysis                       │        │  Country:              │
│  │ "Lower Band = Buy, Upper = Sell"     │        │  United States         │
│  └──────────────────────────────────────┘        │                          │
│                                                   │  Employees:            │
│  ┌──────────────────────────────────────┐        │  161,000               │
│  │ Moving Averages (SMA 20/50/200)     │        │                          │
│  │ Identifies trend direction           │        └──────────────────────────┘
│  │                              HOLD ↗  │
│  │ Trend Analysis                       │
│  │ "Price > SMAs = Uptrend"             │
│  └──────────────────────────────────────┘
│
│  ABOUT COMPANY
│  ───────────────
│  Apple Inc. is an American multinational technology company...
│  [Long description text]
│  Visit Website →
│
├──────────────────────────────────────┴──────────────────────────────┤
└─────────────────────────────────────────────────────────────────────┘
```

## Color Coding

| Signal | Background | Text | Usage |
|--------|-----------|------|-------|
| **BUY** | bg-green-900 | text-green-300 | Strong bullish indicator |
| **SELL** | bg-red-900 | text-red-300 | Strong bearish indicator |
| **HOLD** | bg-blue-900 | text-blue-300 | Neutral/conflicting signals |

## Key Improvements

✅ **Removed:**
- Key Metrics (Market Cap, P/E, 52-week High/Low, Volume)
- Technical Analysis Metrics (50-day MA, 200-day MA, Trend, Volatility)
- Unnecessary metrics API call

✅ **Added:**
- Detailed RSI indicator with explanation
- MACD indicator with value and signal
- Bollinger Bands explanation
- Moving Averages explanation
- Analysis Summary card showing methodology
- Educational text for each indicator

✅ **Benefits:**
- Shows ONLY what the ML algorithm actually calculates
- Each indicator has clear explanation
- Users understand WHY each signal is generated
- Reduced API calls (2 instead of 3)
- Better information architecture
- Dark mode consistent throughout
