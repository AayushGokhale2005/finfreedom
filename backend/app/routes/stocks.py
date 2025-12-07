from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from app.services.stock_service import StockService
from app.models.schemas import StockInfo, StockHistory, StockSearch, StockMetrics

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
    Get AI-powered recommendations for a stock
    Note: This is a placeholder. Will be implemented with your recommendation algorithm later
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
