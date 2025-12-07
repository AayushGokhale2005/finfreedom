# 🤖 Recommendation Algorithm Integration Guide

## 📍 Where the Recommendation Algorithm Will Fit

### File Structure:
```
backend/
├── app/
│   ├── services/
│   │   ├── stock_service.py          # ✅ Already exists
│   │   └── recommendation_service.py  # 🆕 NEW - Recc algo goes here
│   ├── routes/
│   │   ├── stocks.py                  # ✅ Already exists (needs update)
│   │   └── recommendations.py         # 🆕 OPTIONAL - Separate routes
│   └── models/
│       └── schemas.py                 # ✅ Update with new models
```

---

## 1️⃣ Create Recommendation Service

**File**: `/backend/app/services/recommendation_service.py`

This is where your teammate's algorithm code will go:

```python
import numpy as np
from typing import List, Dict
from app.services.stock_service import StockService

class RecommendationService:
    """
    Service for stock recommendations using NLP and ML
    
    This will include:
    - News sentiment analysis (NLP)
    - Twitter/social media sentiment
    - Technical indicators
    - User preference matching
    - Vector math calculations (Calc3)
    """
    
    def __init__(self):
        self.stock_service = StockService()
    
    def get_recommendations(
        self, 
        user_id: str, 
        preferences: Dict = None,
        limit: int = 10
    ) -> List[Dict]:
        """
        Generate personalized stock recommendations
        
        Args:
            user_id: User identifier
            preferences: User investment preferences
            limit: Number of recommendations to return
            
        Returns:
            List of recommended stocks with scores
        """
        # TODO: Your teammate will implement:
        # 1. Fetch user's historical data
        # 2. Analyze market sentiment (NLP)
        # 3. Apply recommendation algorithm
        # 4. Calculate confidence scores
        # 5. Return top recommendations
        
        pass
    
    def analyze_sentiment(self, symbol: str) -> Dict:
        """
        Analyze sentiment from news articles and tweets
        Uses NLP (Natural Language Processing)
        
        Returns:
            {
                "sentiment_score": 0.75,  # -1 to 1
                "sentiment_label": "positive",
                "sources": ["news", "twitter"],
                "key_topics": ["earnings", "product launch"]
            }
        """
        # TODO: Implement NLP sentiment analysis
        pass
    
    def calculate_recommendation_score(
        self,
        stock_data: Dict,
        sentiment: Dict,
        user_preferences: Dict
    ) -> float:
        """
        Calculate final recommendation score using vector math
        Combines multiple factors with weighted scoring
        
        This is where the "Vector Math (Calc3)" from your diagram goes!
        """
        # TODO: Implement vector math scoring algorithm
        pass
    
    def get_similar_stocks(self, symbol: str, limit: int = 5) -> List[Dict]:
        """
        Find stocks similar to the given symbol
        Uses vector similarity algorithms
        """
        # TODO: Implement similarity algorithm
        pass
```

---

## 2️⃣ Update Stock Routes

**File**: `/backend/app/routes/stocks.py`

Update the existing placeholder endpoint (line ~90):

### Current Code (Placeholder):
```python
@router.get("/stocks/{symbol}/recommendations")
async def get_stock_recommendations(symbol: str):
    """
    Get AI-powered recommendations for a stock
    Note: This is a placeholder. Will be integrated later
    """
    return {
        "symbol": symbol.upper(),
        "recommendation": "HOLD",
        "confidence": 0.75,
        "reasons": [
            "Strong fundamentals",
            "Positive market sentiment",
            "Good historical performance"
        ],
        "note": "Recommendation algorithm will be integrated soon"
    }
```

### Updated Code (With Real Algorithm):
```python
from app.services.recommendation_service import RecommendationService

# At the top of the file, add:
recommendation_service = RecommendationService()

# Then replace the placeholder endpoint with:
@router.get("/stocks/{symbol}/recommendations")
async def get_stock_recommendations(
    symbol: str,
    user_id: Optional[str] = Query(None),
    authorization: Optional[str] = Header(None)
):
    """Get AI-powered recommendations for a stock"""
    try:
        # Get sentiment analysis
        sentiment = recommendation_service.analyze_sentiment(symbol)
        
        # Get stock data
        stock_info = stock_service.get_stock_info(symbol)
        
        # Calculate recommendation
        score = recommendation_service.calculate_recommendation_score(
            stock_data=stock_info,
            sentiment=sentiment,
            user_preferences={}  # Get from user_id if available
        )
        
        # Get similar stocks
        similar_stocks = recommendation_service.get_similar_stocks(symbol)
        
        return {
            "symbol": symbol.upper(),
            "recommendation": "BUY" if score > 0.7 else "HOLD" if score > 0.4 else "SELL",
            "confidence": score,
            "sentiment": sentiment,
            "similar_stocks": similar_stocks,
            "reasons": generate_reasons(stock_info, sentiment, score)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 3️⃣ Add New Routes (Optional)

**File**: `/backend/app/routes/recommendations.py` (NEW)

For more complex recommendation features:

```python
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from app.services.recommendation_service import RecommendationService
from app.models.schemas import RecommendationResponse

router = APIRouter()
recommendation_service = RecommendationService()

@router.get("/recommendations/personalized")
async def get_personalized_recommendations(
    user_id: str = Query(...),
    limit: int = Query(10, ge=1, le=50)
):
    """Get personalized recommendations for a user"""
    try:
        recommendations = recommendation_service.get_recommendations(
            user_id=user_id,
            limit=limit
        )
        return recommendations
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendations/trending")
async def get_trending_recommendations():
    """Get recommendations based on current market trends"""
    # TODO: Implement trending recommendations
    pass

@router.post("/recommendations/feedback")
async def submit_recommendation_feedback(
    user_id: str,
    symbol: str,
    helpful: bool
):
    """Record user feedback to improve recommendations"""
    # TODO: Implement feedback system
    pass
```

---

## 4️⃣ Update Pydantic Models

**File**: `/backend/app/models/schemas.py`

Add new models for recommendations:

```python
# Add these to the existing file:

class SentimentAnalysis(BaseModel):
    sentiment_score: float  # -1 to 1
    sentiment_label: str  # positive, neutral, negative
    sources: List[str]
    key_topics: List[str]
    confidence: float

class StockRecommendation(BaseModel):
    symbol: str
    name: str
    recommendation: str  # BUY, HOLD, SELL
    confidence: float
    current_price: float
    target_price: Optional[float]
    sentiment: SentimentAnalysis
    reasons: List[str]
    similar_stocks: List[str]

class UserPreferences(BaseModel):
    risk_tolerance: str  # low, medium, high
    investment_horizon: str  # short, medium, long
    preferred_sectors: List[str]
    min_market_cap: Optional[float]
    dividend_preference: bool
```

---

## 5️⃣ Register New Routes in Main

**File**: `/backend/main.py`

If you create a separate recommendations router:

```python
# Add this import
from app.routes import stocks, auth, recommendations

# Add this line after existing routers
app.include_router(recommendations.router, prefix="/api", tags=["Recommendations"])
```

---

## 6️⃣ Dependencies They Might Need

**File**: `/backend/requirements.txt`

Add these if needed for NLP/ML:

```txt
# NLP Libraries
nltk==3.9.1
transformers==4.47.1
textblob==0.18.0

# ML Libraries  
scikit-learn==1.6.1
torch==2.6.0  # If using deep learning

# For Twitter/News APIs
tweepy==4.16.0
newsapi-python==0.2.9

# Additional utilities
beautifulsoup4==4.14.3  # Already installed
lxml==6.0.2  # Already installed
```

---

## 🔄 Integration Workflow

### When Your Teammate Finishes:

1. **They create**: `recommendation_service.py`
2. **They update**: `stocks.py` (replace placeholder)
3. **They add**: New models to `schemas.py`
4. **They update**: `requirements.txt` (if needed)
5. **You test**: API endpoints still work
6. **Deploy**: Backend with new features

---

## 🧪 Testing the Integration

Once integrated, test with:

```bash
# Test basic recommendation
curl http://localhost:8000/api/stocks/AAPL/recommendations

# Test personalized recommendations
curl "http://localhost:8000/api/recommendations/personalized?user_id=user123"

# Test sentiment analysis
curl http://localhost:8000/api/stocks/AAPL/sentiment
```

---

## 📊 Data Flow

```
User Request
    ↓
stocks.py (routes)
    ↓
recommendation_service.py
    ├→ stock_service.py (get stock data)
    ├→ NLP models (analyze sentiment)
    ├→ ML models (generate recommendations)
    └→ Vector math (calculate scores)
    ↓
Return recommendations to user
```

---

## 💡 Example Integration

Here's what a complete recommendation endpoint might look like:

```python
# In recommendation_service.py
def get_recommendations(self, user_id: str, limit: int = 10):
    # 1. Get user preferences from database
    preferences = get_user_preferences(user_id)
    
    # 2. Fetch potential stocks
    candidate_stocks = self.get_candidate_stocks(preferences)
    
    # 3. For each stock, calculate score
    scored_stocks = []
    for stock in candidate_stocks:
        # Get stock data
        data = self.stock_service.get_stock_info(stock)
        
        # Analyze sentiment
        sentiment = self.analyze_sentiment(stock)
        
        # Calculate score using vector math
        score = self.calculate_recommendation_score(
            stock_data=data,
            sentiment=sentiment,
            user_preferences=preferences
        )
        
        scored_stocks.append({
            "symbol": stock,
            "score": score,
            "sentiment": sentiment,
            "data": data
        })
    
    # 4. Sort by score and return top N
    scored_stocks.sort(key=lambda x: x['score'], reverse=True)
    return scored_stocks[:limit]
```

---

## ✅ Checklist for Integration

When your teammate's code is ready:

- [ ] Create `recommendation_service.py`
- [ ] Update placeholder in `stocks.py`
- [ ] Add new Pydantic models
- [ ] Install any new dependencies
- [ ] Test all endpoints
- [ ] Update API documentation
- [ ] Add error handling
- [ ] Write unit tests (optional)

---

## 📝 Communication Template

Send this to your teammate:

```
Hi! Here's where your recommendation algorithm will integrate:

1. **Main file**: /backend/app/services/recommendation_service.py
2. **Update this**: /backend/app/routes/stocks.py (line ~90)
3. **Add models**: /backend/app/models/schemas.py

I've created a template in recommendation_service.py with all the
methods you'll need to implement. The existing endpoints will call
your code automatically once it's in place.

Let me know if you need:
- Sample data
- API keys
- Database access
- Testing help

See RECOMMENDATION_INTEGRATION.md for full details!
```

---

**This structure keeps your code organized and makes integration seamless!** 🚀
