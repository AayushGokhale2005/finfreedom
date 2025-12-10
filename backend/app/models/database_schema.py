"""
Firestore Database Schema for FinFreedom
=========================================

Collections Structure:
- users: User profile and settings
- user_stocks: User's watchlist and portfolio
- stock_predictions: AI model predictions cache
- recommendations: Stock recommendations from AI
- user_activity: User interaction tracking
"""

from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field, EmailStr

# ============================================================================
# User Collection Schema
# ============================================================================

class UserProfile(BaseModel):
    """User profile stored in Firestore"""
    user_id: str = Field(..., description="Firebase Auth UID")
    email: EmailStr
    display_name: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: datetime = Field(default_factory=datetime.utcnow)
    preferences: Dict = Field(default_factory=dict)
    
    # Firestore document ID = user_id
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "firebase_auth_uid_123",
                "email": "user@example.com",
                "display_name": "John Doe",
                "created_at": "2024-01-01T00:00:00Z",
                "last_login": "2024-01-15T10:30:00Z",
                "preferences": {
                    "theme": "dark",
                    "notifications": True,
                    "risk_tolerance": "moderate"
                }
            }
        }


# ============================================================================
# UserStocks Collection Schema (Watchlist & Portfolio)
# ============================================================================

class UserStock(BaseModel):
    """User's stock in watchlist or portfolio"""
    user_id: str = Field(..., description="Firebase Auth UID")
    ticker: str = Field(..., description="Stock ticker symbol")
    added_at: datetime = Field(default_factory=datetime.utcnow)
    is_portfolio: bool = Field(default=False, description="True if owned, False if just watching")
    
    # Portfolio fields (if is_portfolio = True)
    quantity: Optional[float] = None
    avg_purchase_price: Optional[float] = None
    purchase_date: Optional[datetime] = None
    
    # Tracking
    notes: Optional[str] = None
    alerts_enabled: bool = Field(default=True)
    alert_threshold_up: Optional[float] = Field(default=5.0, description="Alert if price increases by %")
    alert_threshold_down: Optional[float] = Field(default=5.0, description="Alert if price decreases by %")
    
    # Firestore document ID = f"{user_id}_{ticker}"
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "firebase_auth_uid_123",
                "ticker": "AAPL",
                "added_at": "2024-01-10T09:00:00Z",
                "is_portfolio": True,
                "quantity": 10.0,
                "avg_purchase_price": 175.50,
                "purchase_date": "2024-01-05T00:00:00Z",
                "notes": "Long-term hold",
                "alerts_enabled": True,
                "alert_threshold_up": 5.0,
                "alert_threshold_down": 5.0
            }
        }


# ============================================================================
# StockPredictions Collection Schema (AI Model Cache)
# ============================================================================

class StockPrediction(BaseModel):
    """AI model prediction for a stock (cached)"""
    ticker: str
    prediction_date: datetime = Field(default_factory=datetime.utcnow)
    
    # AI Model Outputs
    sentiment: str = Field(..., description="BUY, SELL, HOLD, NEUTRAL, STRONG_BUY, STRONG_SELL")
    confidence: float = Field(..., ge=0.0, le=1.0)
    probability: float = Field(..., ge=0.0, le=1.0, description="Probability of gain")
    
    # Model Details
    model_used: str = Field(..., description="rf, gb, nn, or ensemble")
    regime: str = Field(..., description="BULL, BEAR, SIDEWAYS, TRANSITION")
    ensemble_weights: Optional[Dict[str, float]] = None
    
    # Individual Model Predictions
    rf_prediction: Optional[int] = None
    gb_prediction: Optional[int] = None
    nn_prediction: Optional[int] = None
    
    # Price Context
    current_price: float
    price_change_pct: Optional[float] = None
    
    # Technical Indicators (for reference)
    rsi: Optional[float] = None
    macd: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    
    # Metadata
    valid_until: datetime = Field(..., description="Cache expiry")
    source: str = Field(default="eval_results.py")
    
    # Firestore document ID = f"{ticker}_{prediction_date.strftime('%Y%m%d')}"
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "prediction_date": "2024-01-15T10:00:00Z",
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
                "sma_20": 178.30,
                "sma_50": 175.00,
                "sma_200": 170.50,
                "valid_until": "2024-01-15T16:00:00Z",
                "source": "eval_results.py"
            }
        }


# ============================================================================
# Recommendations Collection Schema
# ============================================================================

class StockRecommendation(BaseModel):
    """Top stock recommendations from AI system"""
    ticker: str
    recommendation_date: datetime = Field(default_factory=datetime.utcnow)
    
    # Recommendation
    action: str = Field(..., description="BUY, SELL, HOLD")
    priority: int = Field(..., ge=1, le=10, description="1=highest, 10=lowest")
    confidence: float = Field(..., ge=0.0, le=1.0)
    
    # Rationale
    reasons: List[str] = Field(default_factory=list)
    risk_level: str = Field(..., description="LOW, MODERATE, HIGH")
    
    # Price Targets
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    time_horizon: str = Field(default="short", description="short, medium, long")
    
    # AI Context
    model_used: str
    regime: str
    sentiment: str
    
    # Performance (updated post-recommendation)
    outcome: Optional[str] = Field(default=None, description="success, failure, pending")
    actual_return: Optional[float] = None
    
    # Firestore document ID = f"{ticker}_{recommendation_date.strftime('%Y%m%d%H%M')}"
    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "AAPL",
                "recommendation_date": "2024-01-15T09:00:00Z",
                "action": "BUY",
                "priority": 1,
                "confidence": 0.88,
                "reasons": [
                    "Strong upward momentum",
                    "Bullish market regime detected",
                    "Technical indicators aligned",
                    "High ensemble model agreement"
                ],
                "risk_level": "MODERATE",
                "target_price": 195.00,
                "stop_loss": 172.00,
                "time_horizon": "short",
                "model_used": "ensemble",
                "regime": "BULL",
                "sentiment": "BUY",
                "outcome": "pending",
                "actual_return": None
            }
        }


# ============================================================================
# UserActivity Collection Schema (Tracking)
# ============================================================================

class UserActivity(BaseModel):
    """Track user interactions for analytics"""
    user_id: str
    activity_type: str = Field(..., description="view, search, add_watchlist, remove_watchlist, etc")
    ticker: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict = Field(default_factory=dict)
    
    # Firestore document ID = auto-generated
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "firebase_auth_uid_123",
                "activity_type": "search",
                "ticker": "AAPL",
                "timestamp": "2024-01-15T10:30:00Z",
                "metadata": {
                    "search_query": "apple stock",
                    "results_count": 5,
                    "clicked_result": True
                }
            }
        }


# ============================================================================
# Firestore Indexes Configuration
# ============================================================================

FIRESTORE_INDEXES = """
Recommended Firestore Composite Indexes:

1. user_stocks collection:
   - Fields: user_id (ASC), added_at (DESC)
   - Purpose: Quickly fetch user's watchlist sorted by recency
   
2. user_stocks collection:
   - Fields: user_id (ASC), is_portfolio (ASC), ticker (ASC)
   - Purpose: Separate portfolio from watchlist queries
   
3. stock_predictions collection:
   - Fields: ticker (ASC), prediction_date (DESC)
   - Purpose: Get latest prediction for a ticker
   
4. stock_predictions collection:
   - Fields: valid_until (ASC), confidence (DESC)
   - Purpose: Find valid high-confidence predictions
   
5. recommendations collection:
   - Fields: recommendation_date (DESC), priority (ASC)
   - Purpose: Get top recent recommendations
   
6. recommendations collection:
   - Fields: ticker (ASC), recommendation_date (DESC)
   - Purpose: Get recommendation history for a ticker
   
7. user_activity collection:
   - Fields: user_id (ASC), timestamp (DESC)
   - Purpose: Get user's recent activity

Single-field indexes (automatic):
- All timestamp fields should be indexed
- ticker fields should be indexed
- user_id fields should be indexed

To create these indexes in Firebase Console:
1. Go to Firestore Database
2. Click "Indexes" tab
3. Add composite indexes as listed above
4. Wait for index creation to complete

Alternatively, use Firebase CLI:
firebase firestore:indexes
"""


# ============================================================================
# Firestore Security Rules
# ============================================================================

FIRESTORE_SECURITY_RULES = """
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    
    // Helper functions
    function isSignedIn() {
      return request.auth != null;
    }
    
    function isOwner(userId) {
      return isSignedIn() && request.auth.uid == userId;
    }
    
    // Users collection - users can only read/write their own profile
    match /users/{userId} {
      allow read: if isOwner(userId);
      allow write: if isOwner(userId);
    }
    
    // UserStocks collection - users can only access their own stocks
    match /user_stocks/{docId} {
      allow read: if isSignedIn() && resource.data.user_id == request.auth.uid;
      allow write: if isSignedIn() && request.resource.data.user_id == request.auth.uid;
    }
    
    // StockPredictions - read-only for all authenticated users
    match /stock_predictions/{predictionId} {
      allow read: if isSignedIn();
      allow write: if false; // Only backend can write
    }
    
    // Recommendations - read-only for all authenticated users
    match /recommendations/{recommendationId} {
      allow read: if isSignedIn();
      allow write: if false; // Only backend can write
    }
    
    // UserActivity - users can only write their own activity
    match /user_activity/{activityId} {
      allow read: if isSignedIn() && resource.data.user_id == request.auth.uid;
      allow write: if isSignedIn() && request.resource.data.user_id == request.auth.uid;
    }
  }
}
"""
