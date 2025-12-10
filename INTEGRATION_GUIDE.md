# FinFreedom AI Integration - Complete Setup Guide

## Overview
FinFreedom now integrates **real-time AI predictions** from `eval_results.py` with **Firestore database** for user data management. The system analyzes **S&P 500 stocks only** using three machine learning models (Random Forest, Gradient Boosting, Neural Network).

---

## 🚀 Quick Start

### 1. Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your Firebase credentials
```

### 2. Configure Firebase

#### Option A: Firebase Console Setup
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create/Select your project
3. Go to Project Settings → Service Accounts
4. Click "Generate New Private Key"
5. Save as `firebase-service-account.json` in `/backend`
6. Update `.env`:
```
FIREBASE_SERVICE_ACCOUNT_KEY=./firebase-service-account.json
```

#### Option B: Use Default Credentials (Deployed environments)
For Google Cloud deployments, Firebase will use default application credentials automatically.

### 3. Create Firestore Indexes

In Firebase Console → Firestore Database → Indexes, create:

```
1. Collection: user_stocks
   Fields: user_id (ASC), added_at (DESC)

2. Collection: user_stocks
   Fields: user_id (ASC), is_portfolio (ASC)

3. Collection: stock_predictions
   Fields: ticker (ASC), prediction_date (DESC)

4. Collection: stock_predictions
   Fields: valid_until (ASC),    (DESC)

5. Collection: recommendations
   Fields: recommendation_date (DESC), priority (ASC)

6. Collection: user_activity
   Fields: user_id (ASC), timestamp (DESC)
```

### 4. Set Firestore Security Rules

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    function isSignedIn() {
      return request.auth != null;
    }
    
    function isOwner(userId) {
      return isSignedIn() && request.auth.uid == userId;
    }
    
    // Users can only access their own data
    match /users/{userId} {
      allow read, write: if isOwner(userId);
    }
    
    match /user_stocks/{docId} {
      allow read, write: if isSignedIn() && resource.data.user_id == request.auth.uid;
    }
    
    // Predictions are read-only for authenticated users
    match /stock_predictions/{predictionId} {
      allow read: if isSignedIn();
      allow write: if false; // Only backend writes
    }
    
    match /recommendations/{recommendationId} {
      allow read: if isSignedIn();
      allow write: if false;
    }
    
    match /user_activity/{activityId} {
      allow read, write: if isSignedIn() && resource.data.user_id == request.auth.uid;
    }
  }
}
```

### 5. Environment Variables

Create `/backend/.env`:
```bash
# Firebase
FIREBASE_SERVICE_ACCOUNT_KEY=./firebase-service-account.json

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,https://your-production-domain.com

# Optional: Rate Limiting
RATE_LIMIT_PER_MINUTE=60
```

### 6. Start Backend

```bash
cd backend
python main.py
```

Backend will be available at: http://localhost:8000

---

## 📊 API Endpoints

### S&P 500 Universe

#### Get S&P 500 List
```
GET /api/stocks/sp500/list?popular_only=false&limit=100
```

Response:
```json
{
  "total": 503,
  "tickers": ["AAPL", "MSFT", "GOOGL", ...],
  "note": "FinFreedom provides AI predictions for S&P 500 stocks only"
}
```

### AI Predictions

#### Get Real-Time Prediction (eval_results.py)
```
GET /api/stocks/{ticker}/prediction
```

Example: `/api/stocks/AAPL/prediction`

Response:
```json
{
  "cached": false,
  "prediction": {
    "ticker": "AAPL",
    "sentiment": "BUY",
    "confidence": 0.85,
    "probability": 0.72,
    "model_used": "ensemble",
    "regime": "BULL",
    "ensemble_weights": {"rf": 0.33, "gb": 0.35, "nn": 0.32},
    "rf_prediction": 1,
    "gb_prediction": 1,
    "nn_prediction": 1,
    "current_price": 180.50,
    "price_change_pct": 2.15,
    "rsi": 68.5,
    "macd": 1.25,
    "risk_level": "MODERATE",
    "valid_until": "2024-01-15T16:00:00Z",
    "source": "eval_results.py"
  },
  "message": "Fresh prediction generated from real-time data"
}
```

#### Get Stock Recommendation
```
GET /api/stocks/{ticker}/recommendation
```

Provides detailed recommendation with reasons, targets, and stop-loss levels.

#### Get Top Recommendations
```
GET /api/recommendations/top?limit=10
```

Returns top BUY recommendations from S&P 500 analysis.

Response:
```json
{
  "cached": false,
  "recommendations": [
    {
      "ticker": "AAPL",
      "action": "BUY",
      "priority": 1,
      "confidence": 0.88,
      "reasons": [
        "Strong upward momentum",
        "Bullish market regime detected",
        "High ensemble model agreement"
      ],
      "risk_level": "MODERATE",
      "target_price": 195.00,
      "stop_loss": 172.00,
      "current_price": 180.50
    }
  ],
  "message": "Fresh recommendations generated from real-time S&P 500 analysis",
  "universe": "S&P 500"
}
```

### User Watchlist & Portfolio

#### Add to Watchlist
```
POST /api/user/watchlist/add
Headers: Authorization: Bearer <firebase-id-token>
Body: {
  "ticker": "AAPL",
  "is_portfolio": false
}
```

#### Add to Portfolio (with holdings)
```
POST /api/user/watchlist/add
Headers: Authorization: Bearer <firebase-id-token>
Body: {
  "ticker": "AAPL",
  "is_portfolio": true,
  "quantity": 10.0,
  "avg_purchase_price": 175.50
}
```

#### Get Watchlist with Live Data
```
GET /api/user/watchlist
Headers: Authorization: Bearer <firebase-id-token>
```

Returns watchlist enriched with:
- Current prices
- AI predictions
- Price changes

#### Get Portfolio with P&L
```
GET /api/user/portfolio
Headers: Authorization: Bearer <firebase-id-token>
```

Returns:
```json
{
  "portfolio": [
    {
      "ticker": "AAPL",
      "quantity": 10.0,
      "avg_purchase_price": 175.50,
      "current_price": 180.50,
      "current_value": 1805.00,
      "cost_basis": 1755.00,
      "pnl": 50.00,
      "pnl_pct": 2.85
    }
  ],
  "summary": {
    "total_value": 1805.00,
    "total_cost": 1755.00,
    "total_pnl": 50.00,
    "total_pnl_pct": 2.85
  }
}
```

---

## 🗄️ Firestore Database Schema

### Collections

#### 1. `users`
```
Document ID: {user_id}
{
  user_id: string
  email: string
  display_name: string
  created_at: timestamp
  last_login: timestamp
  preferences: {
    theme: string
    notifications: boolean
    risk_tolerance: string
  }
}
```

#### 2. `user_stocks` (Watchlist & Portfolio)
```
Document ID: {user_id}_{ticker}
{
  user_id: string
  ticker: string
  added_at: timestamp
  is_portfolio: boolean
  quantity: number (optional)
  avg_purchase_price: number (optional)
  purchase_date: timestamp (optional)
  alerts_enabled: boolean
  alert_threshold_up: number
  alert_threshold_down: number
}
```

#### 3. `stock_predictions` (AI Cache)
```
Document ID: {ticker}_{YYYYMMDD}
{
  ticker: string
  prediction_date: timestamp
  sentiment: string (BUY/SELL/HOLD/etc)
  confidence: number
  probability: number
  model_used: string (rf/gb/nn/ensemble)
  regime: string (BULL/BEAR/SIDEWAYS/TRANSITION)
  ensemble_weights: object
  rf_prediction: number
  gb_prediction: number
  nn_prediction: number
  current_price: number
  price_change_pct: number
  rsi: number
  macd: number
  sma_20: number
  sma_50: number
  sma_200: number
  valid_until: timestamp
  source: string
}
```

#### 4. `recommendations`
```
Document ID: {ticker}_{YYYYMMDDHHmm}
{
  ticker: string
  recommendation_date: timestamp
  action: string (BUY/SELL/HOLD)
  priority: number
  confidence: number
  reasons: array[string]
  risk_level: string
  target_price: number
  stop_loss: number
  time_horizon: string
  model_used: string
  regime: string
  sentiment: string
  outcome: string (pending/success/failure)
  actual_return: number
}
```

#### 5. `user_activity` (Analytics)
```
Document ID: auto-generated
{
  user_id: string
  activity_type: string (view/search/add_watchlist/etc)
  ticker: string (optional)
  timestamp: timestamp
  metadata: object
}
```

---

## 🎯 How It Works

### Real-Time Sentiment Flow

```
1. User requests prediction for ticker (e.g., AAPL)
   ↓
2. System validates ticker is in S&P 500
   ↓
3. Check Firestore cache (valid for 6 hours)
   ↓
4. If not cached or expired:
   - Call eval_results.py → LiveStockPredictor.predict()
   - Fetches current stock data from Yahoo Finance
   - Calculates technical indicators (RSI, MACD, SMAs, etc.)
   - Runs data through 3 ML models:
     * Random Forest
     * Gradient Boosting
     * Neural Network
   - Decision maker selects best model or creates ensemble
   - Detects market regime (BULL/BEAR/SIDEWAYS/TRANSITION)
   - Applies probabilistic trading logic
   - Generates sentiment (STRONG_BUY/BUY/HOLD/SELL/STRONG_SELL)
   ↓
5. Save prediction to Firestore (cache for 6 hours)
   ↓
6. Return prediction to user
```

### Data Flow Diagram

```
┌─────────────────┐
│   User Request  │
│  (S&P 500 only) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Firestore Check │
│  (6hr cache)    │
└────────┬────────┘
         │
    Cache Miss
         │
         ▼
┌─────────────────┐
│ eval_results.py │
│ LivePredictor   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Yahoo Finance   │
│  Current Data   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ ML Models (3)   │
│ RF, GB, NN      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Decision Maker  │
│ Model Selection │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Probabilistic   │
│ Trading Logic   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Sentiment     │
│   + Confidence  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Cache Firestore │
│ Return to User  │
└─────────────────┘
```

---

## 🎨 Frontend Integration

### Dashboard Updates

Replace dummy data in `frontend/src/app/dashboard/page.tsx`:

```typescript
// Remove hardcoded data
const fetchTopRecommendations = async () => {
  try {
    setRecommendationsLoading(true);
    
    // Get real recommendations from API
    const response = await axios.get(`${API_URL}/api/recommendations/top?limit=10`);
    
    if (response.data && response.data.recommendations) {
      setTopRecommendations(response.data.recommendations);
    }
  } catch (error) {
    console.error('Error fetching recommendations:', error);
  } finally {
    setRecommendationsLoading(false);
  }
};
```

### Stock Detail Page

```typescript
const fetchStockPrediction = async (ticker: string) => {
  try {
    const response = await axios.get(`${API_URL}/api/stocks/${ticker}/prediction`);
    
    if (response.data && response.data.prediction) {
      const prediction = response.data.prediction;
      
      // Display:
      // - Sentiment (BUY/SELL/HOLD)
      // - Confidence
      // - Model used
      // - Market regime
      // - Technical indicators
      // - Risk level
      
      return prediction;
    }
  } catch (error) {
    console.error('Prediction error:', error);
  }
};
```

### Watchlist with Firebase Auth

```typescript
import { auth } from '@/lib/firebase';

const addToWatchlist = async (ticker: string) => {
  try {
    const user = auth.currentUser;
    if (!user) {
      // Redirect to login
      return;
    }
    
    const idToken = await user.getIdToken();
    
    await axios.post(
      `${API_URL}/api/user/watchlist/add`,
      { ticker, is_portfolio: false },
      {
        headers: {
          'Authorization': `Bearer ${idToken}`
        }
      }
    );
    
    // Success!
  } catch (error) {
    console.error('Add to watchlist error:', error);
  }
};
```

---

## 🔐 Authentication Flow

```
1. User signs in with Firebase Auth (frontend)
   ↓
2. Firebase returns ID token
   ↓
3. Frontend includes token in API requests:
   Headers: Authorization: Bearer <id-token>
   ↓
4. Backend verifies token with Firebase Admin SDK
   ↓
5. Extracts user_id from token
   ↓
6. Uses user_id for Firestore operations
```

---

## 📈 Performance Optimizations

### Caching Strategy
- **Predictions**: 6-hour cache (market changes slowly)
- **Recommendations**: 1-hour cache (refresh hourly)
- **User data**: Real-time (no cache)

### Firestore Indexes
All composite indexes created for fast queries:
- User watchlist by recency
- Predictions by confidence
- Recommendations by priority

### Rate Limiting
- Prediction requests: Cached to reduce compute
- Batch operations: Use batch predictions endpoint

---

## 🐛 Troubleshooting

### AI Models Not Loading
```bash
# Check if eval_results.py accessible
cd /path/to/finfreedom_algo
python eval_results.py
```

### Firebase Connection Issues
```bash
# Verify service account key
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/firebase-key.json
python -c "import firebase_admin; firebase_admin.initialize_app()"
```

### S&P 500 Ticker Not Found
- Verify ticker is in `/backend/app/data/sp500_universe.py`
- Check if ticker spelling matches (case-insensitive)

---

## 📊 Testing

### Test AI Prediction
```bash
curl http://localhost:8000/api/stocks/AAPL/prediction
```

### Test Recommendations
```bash
curl http://localhost:8000/api/recommendations/top?limit=5
```

### Test with Auth
```bash
# Get ID token from Firebase Auth
curl -H "Authorization: Bearer YOUR_ID_TOKEN" \
  http://localhost:8000/api/user/watchlist
```

---

## 🚀 Deployment

### Backend
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export FIREBASE_SERVICE_ACCOUNT_KEY=/path/to/key.json

# Run with production server
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Frontend
```bash
cd frontend
npm run build
npm start
```

---

## 📝 Notes

- **S&P 500 Only**: System restricted to S&P 500 universe for quality control
- **Real-Time Data**: Uses `eval_results.py` for live sentiment analysis
- **6-Hour Cache**: Predictions cached to reduce API calls and compute
- **Firestore Security**: User data protected with security rules
- **No Dummy Data**: All data comes from real-time AI predictions

---

For more details, see:
- `/backend/app/models/database_schema.py` - Complete Firestore schema
- `/backend/app/services/ai_model_service.py` - AI integration
- `/backend/app/routes/stocks_v2.py` - API endpoints
