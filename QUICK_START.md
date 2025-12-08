# 🚀 FinFreedom Quick Start Guide

## Your ML-Powered Stock Analysis Platform is Ready!

---

## ✅ What's Running

- **Frontend (Next.js)**: http://localhost:3000
- **Backend (FastAPI)**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## 🎯 Quick Testing Guide

### 1. Open the Application
Visit: http://localhost:3000

### 2. Test the ML Recommendations

#### Option A: Via Dashboard
1. Log in to your account
2. Scroll to "AI-Powered Recommendations" section
3. Click "Refresh" to load top BUY recommendations
4. Click any recommendation to view detailed analysis

#### Option B: Via Search
1. Type a stock symbol in the search box (e.g., "AAPL", "TSLA", "MSFT")
2. Press Enter or click Search
3. Click any result to view ML analysis

### 3. View Stock Details
When viewing a stock, you'll see:
- **ML Recommendation Badge** (BUY/SELL/HOLD)
- **Confidence Score** (0-100%)
- **Technical Indicators** (RSI, MACD, Bollinger Bands, Moving Averages)
- **Key Metrics** (Market Cap, P/E Ratio, Volume)
- **Company Information**

---

## 🧪 Test Specific Stocks

Try these stocks to see the ML recommendations:

```bash
# Apple
http://localhost:3000/stock/AAPL

# Tesla
http://localhost:3000/stock/TSLA

# Microsoft
http://localhost:3000/stock/MSFT

# Amazon
http://localhost:3000/stock/AMZN

# Google
http://localhost:3000/stock/GOOGL
```

---

## 📊 Test Backend API Directly

### Get Recommendation for Apple
```bash
curl http://localhost:8000/api/stocks/AAPL/recommendations
```

### Search for Stocks
```bash
curl "http://localhost:8000/api/stocks/search?q=tesla"
```

### Get Top Recommendations
```bash
curl "http://localhost:8000/api/recommendations/top?limit=5"
```

### Get Stock Details
```bash
curl http://localhost:8000/api/viewstock/AAPL
```

---

## 🎨 Features to Test

### Dashboard Features
- ✅ Stock search with autocomplete
- ✅ AI-powered recommendations
- ✅ Real-time data fetching
- ✅ Beautiful UI with confidence indicators

### Stock Detail Page Features
- ✅ ML recommendation with confidence
- ✅ Technical indicator breakdown
- ✅ Key financial metrics
- ✅ Company information
- ✅ Price trends

### ML Analysis Features
- ✅ RSI (Relative Strength Index)
- ✅ MACD (Moving Average Convergence Divergence)
- ✅ Bollinger Bands
- ✅ Moving Averages (20, 50, 200-day)
- ✅ Weighted signal combination
- ✅ Confidence scoring

---

## 🔄 How to Restart Servers

### Restart Backend
```bash
# Stop
pkill -f "python3 main.py"

# Start
cd /Users/shivendhruv/Projects/FinFreedom/backend
python3 main.py &
```

### Restart Frontend
```bash
# In a terminal
cd /Users/shivendhruv/Projects/FinFreedom/frontend
npm run dev
```

---

## 📈 Expected Behavior

### When You Search for "AAPL"
1. Search results appear instantly
2. Click result → Navigate to `/stock/AAPL`
3. Page loads with:
   - Current price: ~$280
   - ML Recommendation: BUY/SELL/HOLD
   - Confidence: XX%
   - RSI: ~61 (HOLD)
   - MACD: Positive (BUY)
   - And more indicators

### When You View Recommendations
1. Dashboard shows top 5 BUY recommendations
2. Each shows:
   - Stock symbol
   - Current price
   - Confidence score
   - Price change %
   - Individual indicator signals

---

## 🎯 Sample Test Flow

1. **Open**: http://localhost:3000
2. **Login**: Use your Firebase credentials
3. **Search**: Type "AAPL" in search box
4. **View**: Click on Apple Inc. result
5. **Analyze**: See ML recommendation (likely HOLD with 50% confidence)
6. **Check Indicators**:
   - RSI: ~61 (HOLD)
   - MACD: Positive (BUY)
   - Bollinger Bands: (SELL)
   - Moving Averages: (BUY)
7. **Result**: Overall recommendation balances all signals

---

## 🐛 Common Issues

### No Recommendations Showing
**Cause**: Missing historical data files
**Solution**: The `finfreedom_algo/training_data` folder needs CSV files with technical indicators

### Backend Error
**Cause**: Dependencies not installed
**Solution**: 
```bash
cd backend
python3 -m pip install -r requirements.txt
```

### Frontend Not Loading Data
**Cause**: Backend not running
**Solution**: 
```bash
curl http://localhost:8000/health
# If fails, restart backend
```

---

## 🎉 You're All Set!

Your FinFreedom platform is fully integrated with ML-powered stock recommendations!

**Next Actions:**
1. Test the search functionality
2. View stock recommendations
3. Analyze different stocks
4. Check the technical indicators
5. Make informed investment decisions!

**Happy Investing! 📈💰**
