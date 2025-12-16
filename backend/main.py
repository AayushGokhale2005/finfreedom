from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth
from app.routes import stocks_v2 as stocks  # Use new integrated routes
from app.routes import ai_insights
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="FinFreedom API",
    description="AI-powered stock analysis API with ML predictions and Firestore",
    version="2.0.0"
)

# Configure CORS
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api", tags=["Authentication"])
app.include_router(stocks.router, prefix="/api", tags=["Stocks & AI Predictions"])
app.include_router(ai_insights.router, tags=["AI Insights"])


# ============================================================================
# STARTUP EVENT - Initialize search index
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Initialize search index on startup"""
    try:
        from app.services.search_index import search_index_manager
        from app.data.sp500_universe import SP500_TICKERS
        
        # Initialize the search index with all S&P 500 stocks
        stocks_data = [{'ticker': ticker, 'name': ticker} for ticker in SP500_TICKERS]
        search_index_manager.initialize_with_stocks(stocks_data)
        
        stats = search_index_manager.stats()
        print(f"✓ Search index initialized: {stats['total_items']} stocks indexed")
        print(f"  Buckets: {stats['bucket_count']}, Load factor: {stats['load_factor']:.2%}")
    except Exception as e:
        print(f"⚠ Warning: Failed to initialize search index: {e}")


@app.get("/")
async def root():
    return {
        "message": "Welcome to FinFreedom API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/cache/stats")
async def cache_stats():
    """Get cache statistics"""
    from app.services.cache_service import cache
    return cache.get_stats()

if __name__ == "__main__":
    import uvicorn
    import sys
    from pathlib import Path
    
    # Ensure we're in the backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    
    print(f"🚀 Starting FinFreedom API server on {host}:{port}")
    print(f"📁 Working directory: {os.getcwd()}")
    
    # Use the app object directly instead of string reference
    uvicorn.run(app, host=host, port=port, reload=False)

