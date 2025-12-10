from fastapi import APIRouter, HTTPException, Query, Depends, Header
from typing import Optional, List
from app.services.stock_service import StockService
from app.services.cache_service import cache
from app.services.firestore_service import firestore_service
from app.services.ai_model_service import ai_model_service
from app.models.schemas import StockInfo, StockHistory, StockSearch, StockMetrics
from app.data.sp500_universe import SP500_TICKERS, POPULAR_SP500, is_valid_sp500_ticker, search_sp500_tickers
from datetime import datetime

router = APIRouter()
stock_service = StockService()


# ============================================================================
# Authentication Helper
# ============================================================================

async def get_current_user_id(authorization: Optional[str] = Header(None)) -> Optional[str]:
    """Extract user ID from Firebase ID token (optional)"""
    if not authorization or not authorization.startswith('Bearer '):
        return None
    
    try:
        import firebase_admin
        from firebase_admin import auth
        
        token = authorization.split('Bearer ')[1]
        decoded_token = auth.verify_id_token(token)
        return decoded_token['uid']
    except Exception as e:
        print(f"Auth error: {e}")
        return None


# ============================================================================
# STOCK SEARCH & INFO
# ============================================================================

@router.get("/stocks/sp500/list")
async def get_sp500_list(
    popular_only: bool = Query(False, description="Return only popular S&P 500 stocks"),
    limit: Optional[int] = Query(None, ge=1, le=500, description="Limit results")
):
    """Get list of available S&P 500 stocks"""
    try:
        if popular_only:
            stocks = POPULAR_SP500
        else:
            stocks = SP500_TICKERS
        
        if limit:
            stocks = stocks[:limit]
        
        return {
            "total": len(stocks),
            "tickers": stocks,
            "note": "FinFreedom provides AI predictions for S&P 500 stocks only"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching S&P 500 list: {str(e)}")


@router.get("/stocks/search", response_model=List[StockSearch])
async def search_stocks(
    q: str = Query(..., description="Search query (stock symbol or name)"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results"),
    user_id: Optional[str] = Depends(get_current_user_id)
):
    """Search for stocks by symbol or name (S&P 500 only)"""
    try:
        # Search within S&P 500 universe only
        sp500_matches = search_sp500_tickers(q, limit)
        
        if not sp500_matches:
            return []
        
        # Get detailed info for matched tickers
        results = []
        for symbol in sp500_matches:
            try:
                stock_info = stock_service.get_stock_info(symbol)
                if stock_info:
                    results.append({
                        'symbol': symbol,
                        'name': stock_info.get('name', symbol),
                        'price': stock_info.get('current_price', 0),
                        'change_percent': stock_info.get('change_percent', 0)
                    })
            except:
                continue
        
        # Log user activity
        if user_id and results:
            try:
                firestore_service.log_user_activity(
                    user_id, 
                    'search',
                    metadata={'query': q, 'results_count': len(results), 'sp500_only': True}
                )
            except Exception as e:
                print(f"Failed to log activity: {e}")
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching stocks: {str(e)}")


@router.get("/stocks/trending", response_model=List[StockSearch])
async def get_trending_stocks():
    """Get trending/popular stocks based on user activity"""
    try:
        # Get from Firestore user activity
        try:
            popular = firestore_service.get_popular_stocks(limit=10, days=7)
            if popular:
                results = []
                for item in popular:
                    try:
                        stock_info = stock_service.get_stock_info(item['ticker'])
                        if stock_info:
                            results.append({
                                'symbol': item['ticker'],
                                'name': stock_info.get('name', item['ticker']),
                                'price': stock_info.get('current_price', 0),
                                'change_percent': stock_info.get('change_percent', 0)
                            })
                    except:
                        continue
                if results:
                    return results
        except Exception as e:
            print(f"Firestore trending failed: {e}")
        
        # Fallback to default trending
        results = stock_service.get_trending_stocks()
        return results if results else []
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching trending stocks: {str(e)}")


@router.get("/stocks/{symbol}", response_model=StockInfo)
async def get_stock_info(
    symbol: str,
    user_id: Optional[str] = Depends(get_current_user_id)
):
    """Get detailed information about a specific stock"""
    try:
        stock_info = stock_service.get_stock_info(symbol)
        if not stock_info:
            raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
        
        # Log view activity
        if user_id:
            try:
                firestore_service.log_user_activity(user_id, 'view', ticker=symbol)
            except Exception as e:
                print(f"Failed to log activity: {e}")
        
        return stock_info
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock info: {str(e)}")


@router.get("/stocks/{symbol}/history", response_model=List[StockHistory])
async def get_stock_history(
    symbol: str,
    period: str = Query("1mo", description="Time period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max")
):
    """Get historical price data for a stock"""
    try:
        history = stock_service.get_stock_history(symbol, period)
        if not history:
            raise HTTPException(status_code=404, detail=f"No history found for {symbol}")
        return history
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock history: {str(e)}")


@router.get("/stocks/{symbol}/metrics", response_model=StockMetrics)
async def get_stock_metrics(symbol: str):
    """Get calculated metrics and indicators for a stock"""
    try:
        metrics = stock_service.calculate_basic_metrics(symbol)
        if not metrics:
            raise HTTPException(status_code=404, detail=f"Could not calculate metrics for {symbol}")
        return metrics
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating stock metrics: {str(e)}")


# ============================================================================
# AI PREDICTIONS & RECOMMENDATIONS
# ============================================================================

@router.get("/stocks/{symbol}/prediction")
async def get_stock_prediction(symbol: str):
    """
    Get AI model prediction for a stock (S&P 500 only)
    Uses real-time data from eval_results.py
    Integrates: Random Forest, Gradient Boosting, Neural Network
    """
    try:
        # Validate S&P 500
        if not is_valid_sp500_ticker(symbol):
            raise HTTPException(
                status_code=400,
                detail=f"{symbol} is not in S&P 500 universe. Only S&P 500 stocks are supported for predictions."
            )
        
        # Check cache in Firestore first
        try:
            cached_prediction = firestore_service.get_stock_prediction(symbol.upper())
            if cached_prediction:
                return {
                    "cached": True,
                    "prediction": cached_prediction,
                    "message": "Using cached prediction (refreshes every 6 hours)"
                }
        except Exception as e:
            print(f"Firestore cache check failed: {e}")
        
        # Get fresh prediction from AI model using eval_results.py
        if not ai_model_service.is_available():
            raise HTTPException(
                status_code=503, 
                detail="AI prediction service unavailable. Please try again later."
            )
        
        prediction = ai_model_service.get_prediction(symbol)
        
        if not prediction:
            raise HTTPException(
                status_code=404,
                detail=f"Could not generate prediction for {symbol}. Stock data may be unavailable."
            )
        
        # Save to Firestore for caching (don't let this fail the response)
        try:
            firestore_service.save_stock_prediction(prediction)
        except Exception as e:
            print(f"⚠ Warning: Failed to cache prediction in Firestore: {e}")
            # Continue anyway - caching failure shouldn't break the response
        
        return {
            "cached": False,
            "prediction": prediction,
            "message": "Fresh prediction generated from real-time data"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"✗ Error generating prediction: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error generating prediction: {str(e)}"
        )


@router.get("/stocks/{symbol}/recommendation")
async def get_stock_recommendation(symbol: str):
    """
    Get detailed AI recommendation for a stock
    Returns: action (BUY/SELL/HOLD), confidence, reasons, targets
    """
    try:
        # Get prediction first
        prediction_response = await get_stock_prediction(symbol)
        prediction = prediction_response['prediction']
        
        # Generate recommendation from prediction
        sentiment = prediction['sentiment']
        confidence = prediction['confidence']
        
        # Determine action
        if sentiment in ['STRONG_BUY', 'BUY']:
            action = 'BUY'
        elif sentiment in ['STRONG_SELL', 'SELL']:
            action = 'SELL'
        else:
            action = 'HOLD'
        
        # Generate reasons
        reasons = []
        if sentiment == 'STRONG_BUY':
            reasons.append("Very strong buy signal from AI ensemble")
        elif sentiment == 'BUY':
            reasons.append("Positive buy signal detected")
        elif sentiment == 'HOLD':
            reasons.append("Neutral signal - hold current position")
        elif sentiment == 'SELL':
            reasons.append("Negative sell signal detected")
        elif sentiment == 'STRONG_SELL':
            reasons.append("Very strong sell signal - consider exiting")
        
        if confidence > 0.80:
            reasons.append(f"High model confidence ({confidence:.1%})")
        elif confidence > 0.60:
            reasons.append(f"Moderate model confidence ({confidence:.1%})")
        
        if prediction['regime'] == 'BULL':
            reasons.append("Bullish market regime detected")
        elif prediction['regime'] == 'BEAR':
            reasons.append("Bearish market - increased caution")
        elif prediction['regime'] == 'SIDEWAYS':
            reasons.append("Range-bound market conditions")
        
        # Price targets
        current_price = prediction['current_price']
        target_price = current_price * 1.10 if action == 'BUY' else current_price * 0.90
        stop_loss = current_price * 0.95 if action == 'BUY' else current_price * 1.05
        
        recommendation = {
            'ticker': symbol.upper(),
            'action': action,
            'confidence': confidence,
            'reasons': reasons,
            'current_price': current_price,
            'target_price': round(target_price, 2),
            'stop_loss': round(stop_loss, 2),
            'sentiment': sentiment,
            'regime': prediction['regime'],
            'model_used': prediction['model_used'],
            'risk_level': prediction.get('risk_level', 'MODERATE'),
            'timestamp': datetime.now().isoformat()
        }
        
        return recommendation
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating recommendation: {str(e)}"
        )


@router.get("/recommendations/top")
async def get_top_recommendations(limit: int = Query(10, ge=1, le=50)):
    """
    Get top stock recommendations from S&P 500 universe
    Uses real-time AI predictions from eval_results.py
    Returns stocks with BUY/STRONG_BUY sentiment sorted by confidence
    """
    try:
        # Check Firestore cache first (valid for 1 hour)
        try:
            cached_recs = firestore_service.get_top_recommendations(limit=limit)
            if cached_recs and len(cached_recs) >= 5:  # At least 5 recommendations
                # Check if recommendations are still fresh (within 1 hour)
                if cached_recs[0].get('recommendation_date'):
                    rec_date = datetime.fromisoformat(cached_recs[0]['recommendation_date'].replace('Z', '+00:00'))
                    if (datetime.utcnow() - rec_date).total_seconds() < 3600:  # 1 hour
                        return {
                            "cached": True,
                            "recommendations": cached_recs,
                            "message": "Using cached recommendations (refreshes hourly)",
                            "universe": "S&P 500"
                        }
        except Exception as e:
            print(f"Firestore cache failed: {e}")
        
        # Generate fresh recommendations from S&P 500 universe
        if not ai_model_service.is_available():
            raise HTTPException(
                status_code=503,
                detail="AI recommendation service unavailable. Please try again later."
            )
        
        print(f"📊 Generating fresh recommendations from S&P 500...")
        recommendations = ai_model_service.get_top_recommendations(limit=limit)
        
        if not recommendations:
            raise HTTPException(
                status_code=404,
                detail="No BUY recommendations available at this time. Market conditions may not favor buying."
            )
        
        # Save to Firestore
        for rec in recommendations:
            try:
                firestore_service.save_recommendation(rec)
            except Exception as e:
                print(f"Failed to save recommendation: {e}")
        
        return {
            "cached": False,
            "recommendations": recommendations,
            "message": f"Fresh recommendations generated from real-time S&P 500 analysis",
            "universe": "S&P 500"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating recommendations: {str(e)}"
        )


# ============================================================================
# USER WATCHLIST & PORTFOLIO
# ============================================================================

@router.post("/user/watchlist/add")
async def add_to_watchlist(
    ticker: str,
    is_portfolio: bool = False,
    quantity: Optional[float] = None,
    avg_purchase_price: Optional[float] = None,
    user_id: str = Depends(get_current_user_id)
):
    """Add stock to user's watchlist or portfolio"""
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        result = firestore_service.add_to_watchlist(
            user_id, ticker, is_portfolio, quantity, avg_purchase_price
        )
        
        firestore_service.log_user_activity(
            user_id, 'add_watchlist', ticker=ticker,
            metadata={'is_portfolio': is_portfolio}
        )
        
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error adding to watchlist: {str(e)}"
        )


@router.delete("/user/watchlist/remove/{ticker}")
async def remove_from_watchlist(
    ticker: str,
    user_id: str = Depends(get_current_user_id)
):
    """Remove stock from user's watchlist"""
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        firestore_service.remove_from_watchlist(user_id, ticker)
        
        firestore_service.log_user_activity(
            user_id, 'remove_watchlist', ticker=ticker
        )
        
        return {"success": True}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error removing from watchlist: {str(e)}"
        )


@router.get("/user/watchlist")
async def get_user_watchlist(user_id: str = Depends(get_current_user_id)):
    """Get user's complete watchlist with live prices and predictions"""
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        watchlist = firestore_service.get_user_watchlist(user_id)
        
        # Enrich with current prices and predictions
        enriched = []
        for item in watchlist:
            ticker = item['ticker']
            try:
                # Get current price
                stock_info = stock_service.get_stock_info(ticker)
                
                # Get prediction if available
                prediction = None
                try:
                    prediction = firestore_service.get_stock_prediction(ticker)
                except:
                    pass
                
                enriched_item = {
                    **item,
                    'current_price': stock_info.get('current_price') if stock_info else None,
                    'price_change_pct': stock_info.get('change_percent') if stock_info else None,
                    'prediction': prediction
                }
                
                enriched.append(enriched_item)
            except Exception as e:
                print(f"Error enriching {ticker}: {e}")
                enriched.append(item)
        
        return enriched
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching watchlist: {str(e)}"
        )


@router.get("/user/portfolio")
async def get_user_portfolio(user_id: str = Depends(get_current_user_id)):
    """Get user's portfolio (owned stocks only) with P&L"""
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        portfolio = firestore_service.get_user_portfolio(user_id)
        
        # Calculate P&L
        enriched = []
        total_value = 0
        total_cost = 0
        
        for item in portfolio:
            ticker = item['ticker']
            try:
                stock_info = stock_service.get_stock_info(ticker)
                current_price = stock_info.get('current_price', 0) if stock_info else 0
                
                quantity = item.get('quantity', 0)
                avg_purchase = item.get('avg_purchase_price', 0)
                
                current_value = current_price * quantity
                cost_basis = avg_purchase * quantity
                pnl = current_value - cost_basis
                pnl_pct = (pnl / cost_basis * 100) if cost_basis > 0 else 0
                
                total_value += current_value
                total_cost += cost_basis
                
                enriched_item = {
                    **item,
                    'current_price': current_price,
                    'current_value': round(current_value, 2),
                    'cost_basis': round(cost_basis, 2),
                    'pnl': round(pnl, 2),
                    'pnl_pct': round(pnl_pct, 2)
                }
                
                enriched.append(enriched_item)
            except Exception as e:
                print(f"Error processing {ticker}: {e}")
                enriched.append(item)
        
        total_pnl = total_value - total_cost
        total_pnl_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0
        
        return {
            'portfolio': enriched,
            'summary': {
                'total_value': round(total_value, 2),
                'total_cost': round(total_cost, 2),
                'total_pnl': round(total_pnl, 2),
                'total_pnl_pct': round(total_pnl_pct, 2)
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching portfolio: {str(e)}"
        )


@router.get("/user/activity")
async def get_user_activity(
    limit: int = Query(50, ge=1, le=200),
    user_id: str = Depends(get_current_user_id)
):
    """Get user's recent activity"""
    if not user_id:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    try:
        activity = firestore_service.get_user_activity(user_id, limit=limit)
        return activity
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching activity: {str(e)}"
        )
