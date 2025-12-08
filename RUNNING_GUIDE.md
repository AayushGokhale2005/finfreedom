# FinFreedom Application - Running Guide ✅

## ✅ Application is Running!

Both servers are now active and ready to use.

### Server Status
- **Backend**: ✅ Running on http://localhost:8000 (Port 8000)
- **Frontend**: ✅ Running on http://localhost:3000 (Port 3000)

---

## 🚀 How to Access the Application

### 1. Open in Browser
```
http://localhost:3000
```

### 2. You'll See
- Landing page with feature overview
- "Sign Up" and "Login" options
- Project description

### 3. Create Account or Login
- Click **"Sign Up"** to create a new account
- Or use existing credentials to **"Login"**

### 4. Access Dashboard
- After login, click "Dashboard" or navigate directly
- View stock prices and recommendations
- Search for stocks

---

## 📊 What You Can Do

### On the Dashboard
✅ **Market Overview** - See top 5 stocks with live prices
  - AAPL: $280.70
  - MSFT: $480.84
  - GOOGL: $317.62
  - AMZN: $229.11
  - TSLA: $454.53

✅ **AI-Powered Recommendations** - Detailed stock cards showing:
  - Current price
  - Price change percentage
  - BUY/SELL/HOLD recommendations
  - Confidence scores
  - Technical signal breakdown

✅ **Search Stocks** - Find any stock by symbol:
  - Type "TSLA", "AAPL", "GOOGL", etc.
  - View analysis and prices
  - Click to see detailed page

### On Stock Detail Pages
✅ **Full Analysis** including:
  - Current price with change percentage
  - AI recommendation badge
  - Confidence score
  - Key metrics (Market Cap, P/E, 52-week high/low, Volume)
  - ML analysis (RSI, MACD, Bollinger Bands, Moving Averages)
  - Company information

---

## 🔌 API Endpoints

The backend provides several API endpoints:

### Get Top Recommendations
```bash
curl http://localhost:8000/api/recommendations/top
```
Returns: 5 recommended stocks with prices and signals

### Get Stock Analysis
```bash
curl http://localhost:8000/api/stocks/TSLA/recommendations
```
Returns: Detailed analysis for TSLA including:
- Price: $454.53
- Recommendation: HOLD
- Confidence: 0.5
- Technical signals: RSI, MACD, BB, SMA

### Search Stocks
```bash
curl "http://localhost:8000/api/stocks/search?q=TSLA&limit=10"
```

### API Documentation
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📱 Features Available

### ✅ Stock Price Display
- Large, formatted prices ($XXX.XX)
- Color-coded changes (🟢 up, 🔴 down)
- Percentage changes with arrows

### ✅ AI Recommendations
- BUY (Green) - Strong buy signal
- SELL (Red) - Strong sell signal
- HOLD (Gray) - Mixed signals

### ✅ Technical Indicators
- **RSI** (Relative Strength Index) - Overbought/oversold
- **MACD** (Moving Average Convergence Divergence) - Momentum
- **Bollinger Bands** - Volatility indicator
- **Moving Averages** - Trend indicator

### ✅ Confidence Scores
- 0-100% confidence in the recommendation
- Visual progress bar showing signal strength

### ✅ User Authentication
- Sign up with email/password
- Secure login
- Protected routes
- Logout functionality

---

## 🛠️ Troubleshooting

### If Backend Not Starting

```bash
# Check if port 8000 is in use
lsof -ti:8000

# Kill any process using port 8000
pkill -f "python3.*main.py"

# Start fresh
cd /Users/shivendhruv/Projects/FinFreedom/backend
python3 main.py
```

### If Frontend Not Starting

```bash
# Check if port 3000 is in use
lsof -ti:3000

# Kill any process using port 3000
pkill -f "next dev"

# Start fresh
cd /Users/shivendhruv/Projects/FinFreedom/frontend
npm run dev
```

### If Connection Errors

1. Make sure both servers are running:
   ```bash
   lsof -ti:8000  # Should return a number
   lsof -ti:3000  # Should return a number
   ```

2. Check that API is responding:
   ```bash
   curl http://localhost:8000/api/recommendations/top
   ```

3. Check frontend is ready:
   ```bash
   curl http://localhost:3000
   ```

---

## 📝 Quick Test

### Test Backend
```bash
curl http://localhost:8000/api/recommendations/top
```
Expected: JSON with 5 stock recommendations

### Test Stock Search
```bash
curl "http://localhost:8000/api/stocks/TSLA/recommendations"
```
Expected: TSLA data with price $454.53

### Test Frontend
Open http://localhost:3000 in browser
Expected: Landing page loads

---

## 📚 Important Files

### Backend
- `backend/main.py` - Main server file
- `backend/app/routes/stocks.py` - API endpoints
- `backend/app/services/recommendation_service.py` - ML analysis

### Frontend
- `frontend/src/app/dashboard/page.tsx` - Dashboard page
- `frontend/src/app/stock/[symbol]/page.tsx` - Stock detail page
- `frontend/src/components/StockPriceCard.tsx` - Price display component

---

## 🌐 Available Stock Symbols

You can search for any of these stocks:

| Ticker | Company |
|--------|---------|
| AAPL | Apple |
| MSFT | Microsoft |
| GOOGL | Google |
| AMZN | Amazon |
| TSLA | Tesla |
| META | Meta |
| NVDA | NVIDIA |
| JPM | JP Morgan |
| V | Visa |
| MA | Mastercard |
| WMT | Walmart |
| PG | Procter & Gamble |
| JNJ | Johnson & Johnson |
| BAC | Bank of America |
| HD | Home Depot |

---

## ✨ Key Features Implemented

✅ **Stock Price Display**
- Dashboard shows current prices
- Individual pages show detailed prices
- Prices from historical ML analysis

✅ **AI Recommendations**
- ML-powered BUY/SELL/HOLD signals
- Confidence scores
- Technical indicator analysis

✅ **Responsive Design**
- Works on desktop, tablet, mobile
- Clean, professional UI
- Easy navigation

✅ **Real-time Data**
- Fresh analysis when page loads
- 15-minute cache for performance
- Historical price data

✅ **User Authentication**
- Secure sign up
- Login protection
- Protected routes

---

## 🎯 Next Steps

1. **Open Browser**: http://localhost:3000
2. **Sign Up**: Create a new account
3. **View Dashboard**: See stock prices and recommendations
4. **Search Stocks**: Try searching for "TSLA"
5. **View Details**: Click on any stock to see full analysis

---

## 📞 System Information

**Development Environment:**
- OS: macOS
- Backend: Python 3.9+ with FastAPI
- Frontend: Next.js 14+ with React 18 and TypeScript
- Database: Firebase (authentication)
- ML: Gradient Boosting and Random Forest models

**Running on:**
- Backend: localhost:8000
- Frontend: localhost:3000
- Database: Firebase Cloud

---

## ✅ Everything is Ready!

Your FinFreedom application is now running with:
- ✅ Stock price display
- ✅ AI recommendations
- ✅ Technical analysis
- ✅ User authentication
- ✅ Responsive design
- ✅ Real-time data

**Open http://localhost:3000 to get started!**
