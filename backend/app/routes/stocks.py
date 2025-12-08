from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from app.services.stock_service import StockService
from app.services.cache_service import cache
from app.models.schemas import StockInfo, StockHistory, StockSearch, StockMetrics

# Optional ML recommendation service
try:
    from app.services.recommendation_service import MLRecommendationService
    recommendation_service = MLRecommendationService()
except Exception as e:
    print(f"Warning: ML recommendation service not available: {e}")
    recommendation_service = None

router = APIRouter()
stock_service = StockService()

@router.get("/stocks/search", response_model=List[StockSearch])
async def search_stocks(
    q: str = Query(..., description="Search query (stock symbol or name)"),
    limit: int = Query(10, ge=1, le=50, description="Maximum number of results")
):
    """Search for stocks by symbol or name"""
    try:
        results = stock_service.search_stocks(q, limit)
        if not results:
            return []
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching stocks: {str(e)}")

@router.get("/stocks/trending", response_model=List[StockSearch])
async def get_trending_stocks():
    """Get trending/popular stocks"""
    try:
        results = stock_service.get_trending_stocks()
        if not results:
            raise HTTPException(status_code=404, detail="No trending stocks found")
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching trending stocks: {str(e)}")

@router.get("/viewstock/{symbol}", response_model=StockInfo)
async def get_stock_info(symbol: str):
    """Get detailed information about a specific stock"""
    try:
        stock_info = stock_service.get_stock_info(symbol)
        if not stock_info:
            raise HTTPException(status_code=404, detail=f"Stock {symbol} not found")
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

@router.get("/stocks/{symbol}/recommendations")
async def get_stock_recommendations(symbol: str):
    """
    Get ML-powered buy/sell/hold recommendations for a stock
    Based on technical indicators: RSI, MACD, Bollinger Bands, Moving Averages
    """
    try:
        if recommendation_service is None:
            return {
                "symbol": symbol.upper(),
                "recommendation": "HOLD",
                "confidence": 0.5,
                "reason": "ML service unavailable - please check backend logs",
                "signals": {}
            }
        
        recommendation = recommendation_service.generate_recommendation(symbol.upper())
        
        if 'error' in recommendation:
            # Try to get basic stock info even if recommendation fails
            try:
                stock_info = stock_service.get_stock_info(symbol)
                return {
                    "symbol": symbol.upper(),
                    "recommendation": "HOLD",
                    "confidence": 0.5,
                    "price": stock_info.get('currentPrice', 0),
                    "signal_breakdown": {},
                    "note": "Limited data available for detailed analysis"
                }
            except:
                raise HTTPException(status_code=404, detail=f"Could not analyze {symbol}")
        
        return recommendation
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating recommendations: {str(e)}")

@router.get("/recommendations/top")
async def get_top_recommendations(
    limit: int = Query(5, ge=1, le=20, description="Number of recommendations to return")
):
    """
    Get top recommendations from popular stocks
    Returns stocks with highest confidence signals
    """
    try:
        # Cache the top recommendations to avoid re-analyzing many tickers on each page load
        cache_key = f"top_recommendations:{limit}"
        cached = cache.get(cache_key)
        if cached:
            return cached

        if recommendation_service is None:
            return {
                "recommendations": [],
                "count": 0,
                "analyzed_stocks": 0,
                "message": "ML service unavailable - please check backend logs"
            }
        
        # Use popular stocks for recommendations
        popular_tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 
                          'JPM', 'V', 'MA', 'WMT', 'PG', 'JNJ', 'BAC', 'HD']
        
        # Get all recommendations (not just BUY) sorted by confidence
        recommendations = recommendation_service.recommend_multiple(
            tickers=popular_tickers,
            limit=limit
        )
        result = {
            "recommendations": recommendations,
            "count": len(recommendations),
            "analyzed_stocks": len(popular_tickers)
        }
        # Cache for 15 minutes
        cache.set(cache_key, result, ttl_seconds=900)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating top recommendations: {str(e)}")
