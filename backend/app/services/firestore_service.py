"""
Firestore Service for FinFreedom
Handles all database operations with Firebase Firestore
"""

import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables early
load_dotenv()

class FirestoreService:
    """Service for interacting with Firestore database"""
    
    _instance = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FirestoreService, cls).__new__(cls)
            cls._instance._initialize_firebase()
        return cls._instance
    
    def _initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        if not firebase_admin._apps:
            try:
                # Try to use service account key
                cred_path = os.getenv('FIREBASE_SERVICE_ACCOUNT_KEY')
                
                # Convert relative path to absolute path
                if cred_path:
                    if not os.path.isabs(cred_path):
                        # Get the directory where this file is located
                        backend_dir = Path(__file__).parent.parent.parent
                        cred_path = str(backend_dir / cred_path)
                    
                    print(f"🔍 Looking for Firebase credentials at: {cred_path}")
                    
                    if os.path.exists(cred_path):
                        print(f"✓ Found Firebase service account key")
                        cred = credentials.Certificate(cred_path)
                        firebase_admin.initialize_app(cred)
                        print("✓ Firebase Admin SDK initialized with service account")
                    else:
                        print(f"⚠ Service account key not found at: {cred_path}")
                        # Try default credentials (for deployed environments)
                        try:
                            firebase_admin.initialize_app()
                            print("✓ Firebase Admin SDK initialized with default credentials")
                        except Exception as default_cred_error:
                            print(f"⚠ Warning: Firebase initialization failed")
                            print(f"  Default credentials also failed: {default_cred_error}")
                            print(f"  Firestore operations will not be available")
                            return
                else:
                    print("⚠ FIREBASE_SERVICE_ACCOUNT_KEY not set in .env")
                    print("  Firestore operations will not be available")
                    return
                    
            except Exception as e:
                print(f"⚠ Warning: Firebase initialization failed: {e}")
                print("  Firestore operations will not be available")
                return
        
        try:
            self._db = firestore.client()
            print("✓ Firestore client initialized successfully")
        except Exception as e:
            print(f"⚠ Warning: Firestore client creation failed: {e}")
            print("  Firestore operations will not be available")
    
    @property
    def db(self):
        """Get Firestore client"""
        if self._db is None:
            raise Exception("Firestore not initialized")
        return self._db
    
    # ========================================================================
    # USER OPERATIONS
    # ========================================================================
    
    def create_user_profile(self, user_id: str, email: str, display_name: Optional[str] = None) -> Dict:
        """Create a new user profile"""
        user_ref = self.db.collection('users').document(user_id)
        
        user_data = {
            'user_id': user_id,
            'email': email,
            'display_name': display_name or email.split('@')[0],
            'created_at': firestore.SERVER_TIMESTAMP,
            'last_login': firestore.SERVER_TIMESTAMP,
            'preferences': {
                'theme': 'dark',
                'notifications': True,
                'risk_tolerance': 'moderate'
            }
        }
        
        user_ref.set(user_data)
        return user_data
    
    def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile"""
        user_ref = self.db.collection('users').document(user_id)
        doc = user_ref.get()
        
        if doc.exists:
            return doc.to_dict()
        return None
    
    def update_user_last_login(self, user_id: str):
        """Update user's last login timestamp"""
        user_ref = self.db.collection('users').document(user_id)
        user_ref.update({'last_login': firestore.SERVER_TIMESTAMP})
    
    def update_user_preferences(self, user_id: str, preferences: Dict):
        """Update user preferences"""
        user_ref = self.db.collection('users').document(user_id)
        user_ref.update({'preferences': preferences})
    
    # ========================================================================
    # USER STOCKS OPERATIONS (Watchlist & Portfolio)
    # ========================================================================
    
    def add_to_watchlist(self, user_id: str, ticker: str, is_portfolio: bool = False, 
                        quantity: Optional[float] = None, 
                        avg_purchase_price: Optional[float] = None) -> Dict:
        """Add stock to user's watchlist or portfolio"""
        doc_id = f"{user_id}_{ticker}"
        stock_ref = self.db.collection('user_stocks').document(doc_id)
        
        stock_data = {
            'user_id': user_id,
            'ticker': ticker.upper(),
            'added_at': firestore.SERVER_TIMESTAMP,
            'is_portfolio': is_portfolio,
            'alerts_enabled': True,
            'alert_threshold_up': 5.0,
            'alert_threshold_down': 5.0
        }
        
        if is_portfolio and quantity is not None and avg_purchase_price is not None:
            stock_data.update({
                'quantity': quantity,
                'avg_purchase_price': avg_purchase_price,
                'purchase_date': firestore.SERVER_TIMESTAMP
            })
        
        stock_ref.set(stock_data, merge=True)
        return stock_data
    
    def remove_from_watchlist(self, user_id: str, ticker: str):
        """Remove stock from watchlist"""
        doc_id = f"{user_id}_{ticker}"
        self.db.collection('user_stocks').document(doc_id).delete()
    
    def get_user_watchlist(self, user_id: str) -> List[Dict]:
        """Get user's complete watchlist"""
        stocks_ref = self.db.collection('user_stocks')
        query = stocks_ref.where('user_id', '==', user_id).order_by('added_at', direction=firestore.Query.DESCENDING)
        
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
    
    def get_user_portfolio(self, user_id: str) -> List[Dict]:
        """Get user's portfolio (owned stocks only)"""
        stocks_ref = self.db.collection('user_stocks')
        query = stocks_ref.where('user_id', '==', user_id).where('is_portfolio', '==', True)
        
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
    
    def is_in_watchlist(self, user_id: str, ticker: str) -> bool:
        """Check if stock is in user's watchlist"""
        doc_id = f"{user_id}_{ticker}"
        doc = self.db.collection('user_stocks').document(doc_id).get()
        return doc.exists
    
    # ========================================================================
    # STOCK PREDICTIONS OPERATIONS (AI Model Cache)
    # ========================================================================
    
    def save_stock_prediction(self, prediction_data: Dict) -> str:
        """Save AI model prediction to Firestore"""
        ticker = prediction_data['ticker']
        date_str = datetime.utcnow().strftime('%Y%m%d')
        doc_id = f"{ticker}_{date_str}"
        
        # Add expiry (predictions valid for 6 hours)
        prediction_data['valid_until'] = datetime.utcnow() + timedelta(hours=6)
        prediction_data['prediction_date'] = firestore.SERVER_TIMESTAMP
        
        pred_ref = self.db.collection('stock_predictions').document(doc_id)
        pred_ref.set(prediction_data, merge=True)
        
        return doc_id
    
    def get_stock_prediction(self, ticker: str) -> Optional[Dict]:
        """Get latest valid prediction for a ticker"""
        # Try today's prediction first
        date_str = datetime.utcnow().strftime('%Y%m%d')
        doc_id = f"{ticker}_{date_str}"
        
        doc = self.db.collection('stock_predictions').document(doc_id).get()
        
        if doc.exists:
            data = doc.to_dict()
            # Check if still valid
            if 'valid_until' in data:
                if isinstance(data['valid_until'], datetime):
                    if data['valid_until'] > datetime.utcnow():
                        return data
                else:
                    # Firestore timestamp - convert to datetime
                    valid_until = data['valid_until'].replace(tzinfo=None)
                    if valid_until > datetime.utcnow():
                        return data
        
        # If not found or expired, query for latest valid prediction
        preds_ref = self.db.collection('stock_predictions')
        query = (preds_ref
                .where('ticker', '==', ticker)
                .where('valid_until', '>', datetime.utcnow())
                .order_by('valid_until', direction=firestore.Query.DESCENDING)
                .limit(1))
        
        docs = list(query.stream())
        if docs:
            return docs[0].to_dict()
        
        return None
    
    def get_all_valid_predictions(self, limit: int = 20) -> List[Dict]:
        """Get all valid predictions sorted by confidence"""
        preds_ref = self.db.collection('stock_predictions')
        query = (preds_ref
                .where('valid_until', '>', datetime.utcnow())
                .order_by('valid_until', direction=firestore.Query.DESCENDING)
                .order_by('confidence', direction=firestore.Query.DESCENDING)
                .limit(limit))
        
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
    
    # ========================================================================
    # RECOMMENDATIONS OPERATIONS
    # ========================================================================
    
    def save_recommendation(self, recommendation_data: Dict) -> str:
        """Save stock recommendation"""
        ticker = recommendation_data['ticker']
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M')
        doc_id = f"{ticker}_{timestamp}"
        
        recommendation_data['recommendation_date'] = firestore.SERVER_TIMESTAMP
        
        rec_ref = self.db.collection('recommendations').document(doc_id)
        rec_ref.set(recommendation_data, merge=True)
        
        return doc_id
    
    def get_top_recommendations(self, limit: int = 10) -> List[Dict]:
        """Get top recommendations sorted by priority and date"""
        recs_ref = self.db.collection('recommendations')
        
        # Get recent recommendations (last 24 hours)
        yesterday = datetime.utcnow() - timedelta(days=1)
        
        query = (recs_ref
                .where('recommendation_date', '>', yesterday)
                .order_by('recommendation_date', direction=firestore.Query.DESCENDING)
                .order_by('priority', direction=firestore.Query.ASCENDING)
                .limit(limit))
        
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
    
    def get_recommendation_history(self, ticker: str, limit: int = 10) -> List[Dict]:
        """Get recommendation history for a ticker"""
        recs_ref = self.db.collection('recommendations')
        query = (recs_ref
                .where('ticker', '==', ticker)
                .order_by('recommendation_date', direction=firestore.Query.DESCENDING)
                .limit(limit))
        
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
    
    def update_recommendation_outcome(self, doc_id: str, outcome: str, actual_return: float):
        """Update recommendation with actual outcome"""
        rec_ref = self.db.collection('recommendations').document(doc_id)
        rec_ref.update({
            'outcome': outcome,
            'actual_return': actual_return
        })
    
    # ========================================================================
    # USER ACTIVITY TRACKING
    # ========================================================================
    
    def log_user_activity(self, user_id: str, activity_type: str, 
                         ticker: Optional[str] = None, metadata: Optional[Dict] = None):
        """Log user activity"""
        activity_data = {
            'user_id': user_id,
            'activity_type': activity_type,
            'timestamp': firestore.SERVER_TIMESTAMP,
            'metadata': metadata or {}
        }
        
        if ticker:
            activity_data['ticker'] = ticker
        
        self.db.collection('user_activity').add(activity_data)
    
    def get_user_activity(self, user_id: str, limit: int = 50) -> List[Dict]:
        """Get user's recent activity"""
        activity_ref = self.db.collection('user_activity')
        query = (activity_ref
                .where('user_id', '==', user_id)
                .order_by('timestamp', direction=firestore.Query.DESCENDING)
                .limit(limit))
        
        docs = query.stream()
        return [doc.to_dict() for doc in docs]
    
    def get_popular_stocks(self, limit: int = 10, days: int = 7) -> List[Dict]:
        """Get most viewed/searched stocks"""
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        activity_ref = self.db.collection('user_activity')
        query = (activity_ref
                .where('activity_type', 'in', ['view', 'search'])
                .where('timestamp', '>', cutoff))
        
        docs = query.stream()
        
        # Count occurrences
        ticker_counts = {}
        for doc in docs:
            data = doc.to_dict()
            if 'ticker' in data and data['ticker']:
                ticker = data['ticker']
                ticker_counts[ticker] = ticker_counts.get(ticker, 0) + 1
        
        # Sort by count
        sorted_tickers = sorted(ticker_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [
            {'ticker': ticker, 'view_count': count}
            for ticker, count in sorted_tickers[:limit]
        ]


# Singleton instance - lazy initialization
_firestore_service_instance = None

def get_firestore_service() -> FirestoreService:
    """Get or create Firestore service singleton"""
    global _firestore_service_instance
    if _firestore_service_instance is None:
        _firestore_service_instance = FirestoreService()
    return _firestore_service_instance

# For backward compatibility
firestore_service = get_firestore_service()
