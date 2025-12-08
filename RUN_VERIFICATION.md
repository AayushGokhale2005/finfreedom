# 🚀 FinFreedom - Quick Command Reference

## ✅ Current Status
- ✅ Backend: **RUNNING** on http://localhost:8000
- ✅ Frontend: **RUNNING** on http://localhost:3000
- ✅ ML Integration: **ACTIVE**

---

## 🎯 Quick Verification (Copy & Paste)

### 1. Test Backend API
```bash
curl http://localhost:8000/api/stocks/AAPL/recommendations
```

### 2. Open Frontend
Open your browser and go to:
```
http://localhost:3000
```

### 3. View Stock Details
```
http://localhost:3000/stock/AAPL
http://localhost:3000/stock/TSLA
http://localhost:3000/stock/MSFT
```

---

## 📊 What You Should See

### On Dashboard (http://localhost:3000/dashboard):
- Welcome message
- Stock search box
- AI-Powered Recommendations section

### On Stock Page (http://localhost:3000/stock/AAPL):
- Current price: **$280.70**
- ML Recommendation: **HOLD** 
- Confidence: **50%**
- Technical Indicators:
  - RSI: HOLD (61.27)
  - MACD: BUY (5.29)
  - Bollinger Bands: SELL
  - Moving Averages: BUY

---

## 🔄 If You Need to Restart

### Restart Backend
```bash
pkill -f "python3 main.py"
cd /Users/shivendhruv/Projects/FinFreedom/backend
python3 main.py &
```

### Restart Frontend
```bash
cd /Users/shivendhruv/Projects/FinFreedom/frontend
npm run dev
```

---

## ✅ Verification Tests

Run these commands to verify everything works:

```bash
# Backend health check
curl http://localhost:8000/health

# Test ML recommendation
curl http://localhost:8000/api/stocks/AAPL/recommendations

# Test search
curl "http://localhost:8000/api/stocks/search?q=apple"

# Test top recommendations
curl "http://localhost:8000/api/recommendations/top?limit=3"
```

---

## 🎉 Your App is Working If:

✅ Backend responds with stock data
✅ Frontend loads at localhost:3000
✅ You can login/signup
✅ Dashboard shows AI recommendations
✅ Stock search returns results
✅ Stock detail pages show ML analysis

**Everything is ready to use!** 🚀
