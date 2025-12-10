"""
AI Model Integration Service
Connects FastAPI backend with the ML prediction system (eval_results.py)
Uses real-time sentiment analysis on S&P 500 stocks only
"""

import sys
import os
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# Add finfreedom_algo to path
ALGO_PATH = Path(__file__).parent.parent.parent.parent / 'finfreedom_algo'
if str(ALGO_PATH) not in sys.path:
    sys.path.insert(0, str(ALGO_PATH))

# Import S&P 500 universe
from app.data.sp500_universe import SP500_TICKERS, POPULAR_SP500, is_valid_sp500_ticker

try:
    from eval_results import LiveStockPredictor
    from probabilistic_trading import detect_market_regime
    from decision_maker import ModelDecisionMaker
    AI_AVAILABLE = True
    print("✓ AI models loaded successfully")
except ImportError as e:
    print(f"⚠ Warning: Could not import AI models: {e}")
    AI_AVAILABLE = False


class AIModelService:
    """Service for AI model predictions"""
    
    _instance = None
    _predictor = None
    _decision_maker = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AIModelService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize AI models"""
        global AI_AVAILABLE
        
        if not AI_AVAILABLE:
            print("⚠ AI models not available - predictions will be disabled")
            return
        
        try:
            self._predictor = LiveStockPredictor()
            self._decision_maker = ModelDecisionMaker()
            print("✓ AI prediction service initialized")
        except Exception as e:
            print(f"✗ Error initializing AI models: {e}")
            AI_AVAILABLE = False
    
    def is_available(self) -> bool:
        """Check if AI models are available"""
        return AI_AVAILABLE and self._predictor is not None
    
    def get_prediction(self, ticker: str) -> Optional[Dict]:
        """
        Get AI prediction for a ticker (S&P 500 only)
        Uses eval_results.py LiveStockPredictor for real-time sentiment
        
        Returns:
            Dictionary with prediction data or None if failed
        """
        # Validate S&P 500 ticker
        if not is_valid_sp500_ticker(ticker):
            print(f"⚠ {ticker} is not in S&P 500 universe")
            return None
        
        if not self.is_available():
            print("⚠ AI models not available")
            return None
        
        try:
            print(f"📊 Generating real-time prediction for {ticker}...")
            
            # Use analyze_ticker to get predictions with all data preparation
            result = self._predictor.analyze_ticker(ticker, period='1y')
            
            if result is None:
                print(f"✗ Failed to get prediction for {ticker}")
                return None
            
            # Extract and map data from analyze_ticker result
            sentiment = result.get('sentiment', 'HOLD')
            ensemble_prob = result.get('ensemble_probability', 0.0)
            confidence = ensemble_prob  # Use ensemble probability as confidence
            model_used = result.get('model_used', 'ensemble')
            regime = result.get('market_regime', 'TRANSITION')
            
            # Build weights dictionary
            weights = {}
            if model_used.lower() == 'rf':
                weights = {'rf': 1.0, 'gb': 0.0, 'nn': 0.0}
            elif model_used.lower() == 'gb':
                weights = {'rf': 0.0, 'gb': 1.0, 'nn': 0.0}
            elif model_used.lower() == 'nn':
                weights = {'rf': 0.0, 'gb': 0.0, 'nn': 1.0}
            else:
                weights = {'rf': 0.33, 'gb': 0.33, 'nn': 0.34}
            
            current_price = result.get('current_price', 0.0)
            price_change_pct = result.get('price_change_1d', 0.0)
            rsi = result.get('rsi', None)
            macd = result.get('macd', None)
            
            print(f"✓ Got prediction: {sentiment} (confidence: {confidence:.2%}, regime: {regime})")
            
            # Build prediction response - ensure all values are JSON serializable
            prediction_data = {
                "ticker": ticker,
                "sentiment": str(sentiment),
                "confidence": float(confidence),
                "probability": float(ensemble_prob),
                "model_used": str(model_used),
                "regime": str(regime),
                "ensemble_weights": {k: float(v) for k, v in weights.items()},  # Ensure all floats
                "rf_prediction": int(result.get('rf_prediction')) if result.get('rf_prediction') is not None else None,
                "gb_prediction": int(result.get('gb_prediction')) if result.get('gb_prediction') is not None else None,
                "nn_prediction": int(result.get('nn_prediction')) if result.get('nn_prediction') is not None else None,
                "current_price": float(current_price),
                "price_change_pct": float(price_change_pct),
                "rsi": float(rsi) if rsi is not None else None,
                "macd": float(macd) if macd is not None else None,
                "sma_20": float(result.get('sma_20')) if result.get('sma_20') is not None else None,
                "sma_50": float(result.get('sma_50')) if result.get('sma_50') is not None else None,
                "sma_200": float(result.get('sma_200')) if result.get('sma_200') is not None else None,
                "risk_level": str(self._assess_risk_from_result(result)),
                "valid_until": (datetime.now() + timedelta(hours=6)).isoformat(),
                "source": "eval_results.py"
            }
            
            print(f"✓ Prediction prepared for {ticker}")
            return prediction_data
            
        except Exception as e:
            print(f"✗ Error generating prediction: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_batch_predictions(self, tickers: List[str]) -> Dict[str, Optional[Dict]]:
        """Get predictions for multiple tickers"""
        predictions = {}
        
        for ticker in tickers:
            predictions[ticker] = self.get_prediction(ticker)
        
        return predictions
    
    def get_top_recommendations(self, limit: int = 10) -> List[Dict]:
        """
        Get top stock recommendations from S&P 500 universe
        Uses real-time predictions from eval_results.py
        
        Returns list of stocks with BUY/STRONG_BUY sentiment, sorted by confidence
        """
        if not self.is_available():
            return []
        
        print(f"📈 Analyzing S&P 500 stocks for top recommendations...")
        
        # Use popular S&P 500 stocks for recommendations
        analyze_tickers = POPULAR_SP500[:30]  # Analyze top 30 popular stocks
        
        recommendations = []
        
        for ticker in analyze_tickers:
            try:
                print(f"  Analyzing {ticker}...")
                prediction = self.get_prediction(ticker)
                
                if prediction and prediction['sentiment'] in ['BUY', 'STRONG_BUY']:
                    # Calculate priority (1 = best)
                    confidence = prediction['confidence']
                    
                    # Determine action and reasons
                    action = 'BUY' if prediction['sentiment'] in ['BUY', 'STRONG_BUY'] else 'HOLD'
                    reasons = self._generate_reasons(prediction)
                    
                    # Estimate targets
                    current_price = prediction['current_price']
                    target_price = current_price * 1.10  # 10% upside target
                    stop_loss = current_price * 0.95  # 5% stop loss
                    
                    rec = {
                        'ticker': ticker,
                        'recommendation_date': datetime.utcnow().isoformat(),
                        'action': action,
                        'priority': 0,  # Will be set after sorting
                        'confidence': confidence,
                        'reasons': reasons,
                        'risk_level': self._assess_risk(prediction),
                        'target_price': round(target_price, 2),
                        'stop_loss': round(stop_loss, 2),
                        'time_horizon': 'short',
                        'model_used': prediction['model_used'],
                        'regime': prediction['regime'],
                        'sentiment': prediction['sentiment'],
                        'current_price': current_price,
                        'price_change_pct': prediction.get('price_change_pct', 0),
                        'outcome': 'pending',
                        'actual_return': None
                    }
                    
                    recommendations.append(rec)
                    print(f"  ✓ {ticker}: {action} (confidence: {confidence:.1%})")
                    
            except Exception as e:
                print(f"  ✗ Error processing {ticker}: {e}")
                continue
        
        # Sort by confidence descending
        recommendations.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Assign priorities
        for i, rec in enumerate(recommendations[:limit]):
            rec['priority'] = i + 1
        
        print(f"✓ Generated {len(recommendations[:limit])} recommendations from S&P 500")
        return recommendations[:limit]
    
    def _generate_reasons(self, prediction: Dict) -> List[str]:
        """Generate human-readable reasons for recommendation"""
        reasons = []
        
        # Sentiment
        if prediction['sentiment'] == 'STRONG_BUY':
            reasons.append("Very strong buy signal from AI models")
        elif prediction['sentiment'] == 'BUY':
            reasons.append("Positive buy signal detected")
        
        # Confidence
        if prediction['confidence'] > 0.80:
            reasons.append(f"High model confidence ({prediction['confidence']:.1%})")
        
        # Regime
        if prediction['regime'] == 'BULL':
            reasons.append("Bullish market conditions detected")
        elif prediction['regime'] == 'BEAR':
            reasons.append("Bearish market - caution advised")
        elif prediction['regime'] == 'SIDEWAYS':
            reasons.append("Sideways market - range-bound trading")
        
        # Model agreement
        if prediction.get('rf_prediction') == prediction.get('gb_prediction') == prediction.get('nn_prediction'):
            reasons.append("All three AI models agree on direction")
        
        # Technical indicators
        if prediction.get('rsi'):
            rsi = prediction['rsi']
            if rsi < 30:
                reasons.append(f"RSI oversold ({rsi:.1f})")
            elif rsi > 70:
                reasons.append(f"RSI overbought ({rsi:.1f})")
        
        # Price momentum
        if prediction.get('price_change_pct'):
            pct = prediction['price_change_pct']
            if abs(pct) > 2:
                direction = "upward" if pct > 0 else "downward"
                reasons.append(f"Strong {direction} momentum ({pct:+.2f}%)")
        
        return reasons
    
    def _assess_risk_from_result(self, result: Dict) -> str:
        """Assess risk level based on analyze_ticker result"""
        risk_score = 0
        
        # Confidence based on ensemble probability
        ensemble_prob = result.get('ensemble_probability', 0.5)
        confidence = ensemble_prob
        if confidence < 0.60:
            risk_score += 2
        elif confidence < 0.75:
            risk_score += 1
        
        # Regime
        regime = result.get('market_regime', 'TRANSITION')
        if regime == 'BEAR':
            risk_score += 2
        elif regime == 'TRANSITION':
            risk_score += 1
        
        # Volatility (using price change as proxy)
        price_change = result.get('price_change_1d', 0.0)
        if abs(price_change) > 5:
            risk_score += 1
        
        # RSI extremes
        rsi = result.get('rsi')
        if rsi is not None:
            if rsi > 75 or rsi < 25:
                risk_score += 1
        
        # Map score to risk level
        if risk_score >= 4:
            return 'HIGH'
        elif risk_score >= 2:
            return 'MODERATE'
        else:
            return 'LOW'
    
    def _assess_risk(self, prediction: Dict) -> str:
        """Assess risk level based on prediction data"""
        risk_score = 0
        
        # Confidence (lower = higher risk)
        if prediction['confidence'] < 0.60:
            risk_score += 2
        elif prediction['confidence'] < 0.75:
            risk_score += 1
        
        # Regime
        if prediction['regime'] == 'BEAR':
            risk_score += 2
        elif prediction['regime'] == 'TRANSITION':
            risk_score += 1
        
        # Volatility (using price change as proxy)
        if prediction.get('price_change_pct'):
            if abs(prediction['price_change_pct']) > 5:
                risk_score += 1
        
        # RSI extremes
        if prediction.get('rsi'):
            rsi = prediction['rsi']
            if rsi > 75 or rsi < 25:
                risk_score += 1
        
        # Map score to risk level
        if risk_score >= 4:
            return 'HIGH'
        elif risk_score >= 2:
            return 'MODERATE'
        else:
            return 'LOW'


# Singleton instance
ai_model_service = AIModelService()


# Import pandas if needed
try:
    import pandas as pd
    from datetime import timedelta
except ImportError:
    pass
