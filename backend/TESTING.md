# 🧪 Backend Testing Guide

## ✅ Your Backend is Running!

**Backend URL**: http://localhost:8000  
**Frontend URL**: http://localhost:3000  
**API Documentation**: http://localhost:8000/docs

---

## 🚀 Quick Test - Is Backend Working?

### Option 1: Open API Documentation (Easiest)
Open this URL in your browser:
```
http://localhost:8000/docs
```

You'll see a beautiful interactive API documentation where you can test all endpoints!

### Option 2: Command Line Tests

```bash
# Test root endpoint
curl http://localhost:8000/

# Test health check
curl http://localhost:8000/health

# Search for stocks
curl "http://localhost:8000/api/stocks/search?q=AAPL"

# Get stock info for Apple
curl http://localhost:8000/api/viewstock/AAPL

# Get trending stocks
curl http://localhost:8000/api/stocks/trending
```

---

## 📊 Available API Endpoints

### 🔐 Authentication
- `POST /api/login/{token}` - Verify Firebase token
- `GET /api/verify` - Check if token is valid

### 📈 Stock Data
- `GET /api/stocks/search?q={query}` - Search for stocks
- `GET /api/viewstock/{symbol}` - Get detailed stock info
- `GET /api/stocks/{symbol}/history?period={period}` - Get price history
- `GET /api/stocks/{symbol}/metrics` - Get calculated metrics
- `GET /api/stocks/trending` - Get popular stocks
- `GET /api/stocks/{symbol}/recommendations` - Get recommendations (placeholder)

### 🔍 Periods for History
- `1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `10y`, `ytd`, `max`

---

## 🎯 Testing Examples

### 1. Get Apple Stock Info
```bash
curl http://localhost:8000/api/viewstock/AAPL | python3 -m json.tool
```

Expected response:
```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "currentPrice": 195.50,
  "sector": "Technology",
  ...
}
```

### 2. Search for Stocks
```bash
curl "http://localhost:8000/api/stocks/search?q=tesla" | python3 -m json.tool
```

### 3. Get Stock History
```bash
curl "http://localhost:8000/api/stocks/AAPL/history?period=1mo" | python3 -m json.tool
```

### 4. Get Stock Metrics
```bash
curl http://localhost:8000/api/stocks/AAPL/metrics | python3 -m json.tool
```

---

## 🌐 Test from Browser

### Interactive API Documentation
Visit: http://localhost:8000/docs

Features:
- ✅ See all available endpoints
- ✅ Test endpoints directly in browser
- ✅ See request/response schemas
- ✅ Try different parameters
- ✅ No coding required!

---

## 🔗 Connect Frontend to Backend

Your frontend is already configured! It will automatically use the backend at `http://localhost:8000`.

The connection is set in `/frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## 📝 Example: Test Stock Search from Frontend

Once you add a search feature to your frontend, it will call:
```javascript
const response = await axios.get(
  `${process.env.NEXT_PUBLIC_API_URL}/api/stocks/search?q=AAPL`
);
```

---

## 🐛 Troubleshooting

### Backend not responding?
```bash
# Check if backend is running
ps aux | grep "python3 main.py"

# Check backend logs
cat /Users/shivendhruv/Projects/FinFreedom/backend/backend.log

# Restart backend
cd /Users/shivendhruv/Projects/FinFreedom/backend
python3 main.py
```

### Frontend not working?
```bash
# Restart frontend
cd /Users/shivendhruv/Projects/FinFreedom/frontend
npm run dev
```

### CORS errors?
The backend is already configured to allow requests from:
- `http://localhost:3000`
- `http://192.168.68.109:3000`

---

## 📦 What Each Endpoint Does

| Endpoint | What It Does | Example |
|----------|-------------|---------|
| `/api/stocks/search` | Find stocks by name/symbol | Search "Apple" or "AAPL" |
| `/api/viewstock/AAPL` | Get full details of Apple stock | Price, market cap, etc. |
| `/api/stocks/AAPL/history` | Get historical prices | Chart data |
| `/api/stocks/AAPL/metrics` | Get technical indicators | Moving averages, trend |
| `/api/stocks/trending` | Get popular stocks | AAPL, MSFT, GOOGL, etc. |
| `/api/login/{token}` | Authenticate user | Verify Firebase token |

---

## 🎨 Next Steps

### Add to Frontend:
1. **Stock Search Bar** - Call `/api/stocks/search`
2. **Stock Detail Page** - Call `/api/viewstock/{symbol}`
3. **Price Charts** - Use history data
4. **Trending Stocks List** - Display on dashboard

### Example React Component:
```typescript
const searchStocks = async (query: string) => {
  const response = await axios.get(
    `${process.env.NEXT_PUBLIC_API_URL}/api/stocks/search?q=${query}`
  );
  return response.data;
};
```

---

## ✨ Features Ready to Use

✅ **Yahoo Finance Integration** - Real stock data  
✅ **Stock Search** - Find any stock  
✅ **Detailed Stock Info** - Price, market cap, PE ratio, etc.  
✅ **Historical Data** - Charts and trends  
✅ **Technical Metrics** - Moving averages, volatility  
✅ **CORS Enabled** - Frontend can call backend  
✅ **Auto-reload** - Backend restarts on code changes  
✅ **API Docs** - Interactive testing interface  

---

## 🎉 Both Servers Running!

- **Frontend**: http://localhost:3000 ✅
- **Backend**: http://localhost:8000 ✅
- **API Docs**: http://localhost:8000/docs ✅

**You're all set!** Your full-stack app is running! 🚀
