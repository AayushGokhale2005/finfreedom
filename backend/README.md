# 🚀 FinFreedom Backend - FastAPI + Yahoo Finance

Complete backend API for the FinFreedom stock investment platform.

## ✅ What's Been Built

### 🏗️ **Complete Backend Structure**
```
backend/
├── main.py                    # FastAPI application entry point
├── requirements.txt           # Python dependencies
├── .env                      # Environment configuration
└── app/
    ├── routes/
    │   ├── auth.py           # Authentication endpoints
    │   └── stocks.py         # Stock data endpoints
    ├── services/
    │   └── stock_service.py  # Yahoo Finance integration
    └── models/
        └── schemas.py        # Pydantic models
```

### 📡 **API Endpoints**

#### **Health & Info**
- `GET /` - Welcome message and API info
- `GET /health` - Health check

#### **Authentication** (`/api`)
- `POST /api/login/{token}` - Verify Firebase token
- `GET /api/verify` - Verify current token validity

#### **Stocks** (`/api`)
- `GET /api/stocks/search?q={query}` - Search for stocks
- `GET /api/stocks/trending` - Get trending stocks
- `GET /api/viewstock/{symbol}` - Get detailed stock info
- `GET /api/stocks/{symbol}/history?period={period}` - Get price history
- `GET /api/stocks/{symbol}/metrics` - Get calculated metrics (MA50, MA200, trend)
- `GET /api/stocks/{symbol}/recommendations` - Get recommendations (placeholder)

---

## 🎯 Quick Start

### 1. Install Dependencies
```bash
cd backend
python3 -m pip install -r requirements.txt
```

### 2. Start the Server
```bash
python3 main.py
```

Server runs on: **http://localhost:8000**

### 3. View API Documentation
Open in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🧪 Test the API

### Using Browser
Visit: http://localhost:8000/docs  
Try out any endpoint directly in the Swagger UI!

### Using curl

**Get trending stocks:**
```bash
curl http://localhost:8000/api/stocks/trending
```

**Search for a stock:**
```bash
curl "http://localhost:8000/api/stocks/search?q=AAPL"
```

**Get stock details:**
```bash
curl http://localhost:8000/api/viewstock/AAPL
```

**Get stock history:**
```bash
curl "http://localhost:8000/api/stocks/AAPL/history?period=1mo"
```

**Get stock metrics:**
```bash
curl http://localhost:8000/api/stocks/AAPL/metrics
```

---

## 📊 Example Responses

### Stock Info (`/api/viewstock/AAPL`)
```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "sector": "Technology",
  "industry": "Consumer Electronics",
  "currentPrice": 193.42,
  "previousClose": 192.53,
  "open": 193.00,
  "dayHigh": 194.50,
  "dayLow": 192.80,
  "volume": 45234567,
  "marketCap": 3000000000000,
  "pe": 31.25,
  "eps": 6.19,
  "dividendYield": 0.0051,
  "fiftyTwoWeekHigh": 198.23,
  "fiftyTwoWeekLow": 164.08,
  "avgVolume": 50000000,
  "beta": 1.24,
  "description": "Apple Inc. designs, manufactures...",
  "website": "https://www.apple.com",
  "employees": 164000
}
```

### Search Results (`/api/stocks/search?q=AAPL`)
```json
[
  {
    "symbol": "AAPL",
    "name": "Apple Inc.",
    "price": 193.42,
    "change": 0.46
  }
]
```

### Stock History (`/api/stocks/AAPL/history?period=5d`)
```json
[
  {
    "date": "2025-12-02",
    "open": 190.50,
    "high": 192.00,
    "low": 189.80,
    "close": 191.45,
    "volume": 48000000
  },
  {
    "date": "2025-12-03",
    "open": 191.50,
    "high": 193.50,
    "low": 191.00,
    "close": 192.80,
    "volume": 52000000
  }
]
```

---

## 🔧 Configuration

### Environment Variables (`.env`)
```env
API_HOST=0.0.0.0           # Server host
API_PORT=8000              # Server port
CORS_ORIGINS=http://localhost:3000  # Allowed origins
ENVIRONMENT=development    # Environment mode
```

### Supported Time Periods for History
- `1d` - 1 day
- `5d` - 5 days
- `1mo` - 1 month (default)
- `3mo` - 3 months
- `6mo` - 6 months
- `1y` - 1 year
- `2y` - 2 years
- `5y` - 5 years
- `10y` - 10 years
- `ytd` - Year to date
- `max` - All available data

---

## 🔌 Connect Frontend to Backend

### Update Frontend `.env.local`
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Example Frontend API Call
```typescript
// Fetch stock info
const response = await axios.get(
  `${process.env.NEXT_PUBLIC_API_URL}/api/viewstock/AAPL`
);

// With authentication
const token = localStorage.getItem('authToken');
const response = await axios.get(
  `${process.env.NEXT_PUBLIC_API_URL}/api/stocks/trending`,
  { headers: { Authorization: `Bearer ${token}` } }
);
```

---

## 🌟 Features

### ✅ **Implemented**
- Real-time stock data from Yahoo Finance
- Stock search functionality
- Detailed stock information
- Historical price data
- Basic technical analysis (MA50, MA200, trend)
- Trending stocks
- CORS enabled for frontend
- Auto-generated API documentation

### 🔜 **Coming Soon** (Add Your Rec Algo Here!)
- AI-powered recommendation system
- News sentiment analysis
- Advanced technical indicators
- User watchlists
- Portfolio tracking
- Real-time WebSocket updates

---

## 📦 Dependencies

- **FastAPI** - Modern web framework
- **Uvicorn** - ASGI server
- **yfinance** - Yahoo Finance data
- **pandas** - Data manipulation
- **numpy** - Numerical computing
- **pydantic** - Data validation
- **python-dotenv** - Environment management
- **firebase-admin** - Firebase integration (optional)

---

## 🚀 Deployment Tips

### For Production:
1. Use a production ASGI server (Uvicorn with workers)
2. Set up proper CORS origins
3. Add rate limiting
4. Implement caching for stock data
5. Use Firebase Admin SDK for token verification
6. Add logging and monitoring
7. Set up HTTPS

### Run with Gunicorn (Production):
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9
```

### Module Not Found
```bash
# Reinstall dependencies
python3 -m pip install -r requirements.txt
```

### CORS Errors
Check that your frontend URL is in the `CORS_ORIGINS` in `.env`

---

## 📚 API Documentation

When server is running:
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

---

## 🎓 Next Steps

1. **Add Recommendation Algorithm**
   - Integrate your NLP model
   - Add sentiment analysis
   - Implement personalized recommendations

2. **Database Integration**
   - Add PostgreSQL/MongoDB
   - Store user preferences
   - Cache stock data

3. **Advanced Features**
   - Real-time price updates via WebSocket
   - Technical indicators (RSI, MACD, etc.)
   - News aggregation
   - Social media sentiment

4. **Connect to Frontend**
   - Update frontend to use API endpoints
   - Add stock search component
   - Display real-time data
   - Show recommendations

---

## 🎉 **Your Backend is Live!**

- **Backend**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:3000

Ready to integrate with your recommendation algorithm! 🚀
