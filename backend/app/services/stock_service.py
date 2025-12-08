import yfinance as yf
from typing import Optional, Dict, List
import pandas as pd
from datetime import datetime, timedelta
import time
from .cache_service import cache, rate_limiter
import threading

class StockService:
    """Service for fetching stock data from Yahoo Finance"""
    
    @staticmethod
    def get_stock_info(symbol: str) -> Optional[Dict]:
        """Get detailed information about a stock with caching"""
        symbol_upper = symbol.upper()
        
        # Check cache first (5 minute TTL)
        cache_key = f"stock_info:{symbol_upper}"
        cached_data = cache.get(cache_key)
        if cached_data:
            print(f"Cache HIT for {symbol_upper}")
            return cached_data
        
        print(f"Cache MISS for {symbol_upper} - fetching from API")
        
        # Fallback company data
        company_names = {
            "AAPL": "Apple Inc.",
            "MSFT": "Microsoft Corporation",
            "GOOGL": "Alphabet Inc.",
            "AMZN": "Amazon.com Inc.",
            "META": "Meta Platforms Inc.",
            "TSLA": "Tesla Inc.",
            "NVDA": "NVIDIA Corporation",
            "JPM": "JPMorgan Chase & Co.",
            "V": "Visa Inc.",
            "WMT": "Walmart Inc.",
            "JNJ": "Johnson & Johnson",
            "PG": "Procter & Gamble Co.",
            "MA": "Mastercard Inc.",
            "HD": "The Home Depot Inc.",
            "DIS": "The Walt Disney Company",
            "BAC": "Bank of America Corp.",
            "NFLX": "Netflix Inc.",
            "ADBE": "Adobe Inc.",
            "CRM": "Salesforce Inc.",
            "PYPL": "PayPal Holdings Inc.",
            "INTC": "Intel Corporation",
            "CSCO": "Cisco Systems Inc.",
            "PFE": "Pfizer Inc.",
            "KO": "The Coca-Cola Company",
            "PEP": "PepsiCo Inc.",
            "TMO": "Thermo Fisher Scientific Inc.",
            "ABBV": "AbbVie Inc.",
            "NKE": "NIKE Inc.",
            "MRK": "Merck & Co. Inc.",
            "AVGO": "Broadcom Inc.",
            "COST": "Costco Wholesale Corporation",
            "DHR": "Danaher Corporation",
            "TXN": "Texas Instruments Inc."
        }
        
        try:
            symbol_upper = symbol.upper()
            # Use global rate limiter to prevent hammering Yahoo Finance
            rate_limiter.wait_if_needed()
            
            stock = yf.Ticker(symbol_upper)
            info = stock.info
            
            # Check if we got valid data
            if info and len(info) > 1:
                stock_data = {
                    "symbol": symbol_upper,
                    "name": info.get("longName", company_names.get(symbol_upper, symbol_upper)),
                    "sector": info.get("sector", "N/A"),
                    "industry": info.get("industry", "N/A"),
                    "currentPrice": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                    "previousClose": info.get("previousClose", 0),
                    "open": info.get("open", 0),
                    "dayHigh": info.get("dayHigh", 0),
                    "dayLow": info.get("dayLow", 0),
                    "volume": info.get("volume", 0),
                    "marketCap": info.get("marketCap", 0),
                    "pe": info.get("trailingPE", 0),
                    "eps": info.get("trailingEps", 0),
                    "dividendYield": info.get("dividendYield", 0),
                    "fiftyTwoWeekHigh": info.get("fiftyTwoWeekHigh", 0),
                    "fiftyTwoWeekLow": info.get("fiftyTwoWeekLow", 0),
                    "avgVolume": info.get("averageVolume", 0),
                    "beta": info.get("beta", 0),
                    "description": info.get("longBusinessSummary", "No description available"),
                    "website": info.get("website", ""),
                    "employees": info.get("fullTimeEmployees", 0),
                }
                # Cache for 5 minutes (300 seconds)
                cache.set(cache_key, stock_data, ttl_seconds=300)
                return stock_data
            else:
                # Return fallback data if API fails
                print(f"Using fallback data for {symbol_upper} - API returned limited data")
                fallback_data = {
                    "symbol": symbol_upper,
                    "name": company_names.get(symbol_upper, symbol_upper),
                    "sector": "N/A",
                    "industry": "N/A",
                    "currentPrice": 0,
                    "previousClose": 0,
                    "open": 0,
                    "dayHigh": 0,
                    "dayLow": 0,
                    "volume": 0,
                    "marketCap": 0,
                    "pe": 0,
                    "eps": 0,
                    "dividendYield": 0,
                    "fiftyTwoWeekHigh": 0,
                    "fiftyTwoWeekLow": 0,
                    "avgVolume": 0,
                    "beta": 0,
                    "description": f"Real-time data temporarily unavailable. {symbol_upper} is a publicly traded company.",
                    "website": "",
                    "employees": 0,
                }
                # Cache fallback data for shorter time (1 minute) since we want to retry sooner
                cache.set(cache_key, fallback_data, ttl_seconds=60)
                return fallback_data
        except Exception as e:
            print(f"Error fetching stock info for {symbol}: {str(e)}")
            # Return fallback data instead of None
            symbol_upper = symbol.upper()
            if symbol_upper in company_names:
                print(f"Using fallback data for {symbol_upper}")
                fallback_data = {
                    "symbol": symbol_upper,
                    "name": company_names.get(symbol_upper, symbol_upper),
                    "sector": "N/A",
                    "industry": "N/A",
                    "currentPrice": 0,
                    "previousClose": 0,
                    "open": 0,
                    "dayHigh": 0,
                    "dayLow": 0,
                    "volume": 0,
                    "marketCap": 0,
                    "pe": 0,
                    "eps": 0,
                    "dividendYield": 0,
                    "fiftyTwoWeekHigh": 0,
                    "fiftyTwoWeekLow": 0,
                    "avgVolume": 0,
                    "beta": 0,
                    "description": f"Real-time data temporarily unavailable due to API rate limits. {symbol_upper} is a publicly traded company. Please try again in a few minutes.",
                    "website": "",
                    "employees": 0,
                }
                # Cache fallback data for shorter time (1 minute)
                cache.set(cache_key, fallback_data, ttl_seconds=60)
                return fallback_data
            return None
    
    @staticmethod
    def get_stock_history(symbol: str, period: str = "1mo") -> Optional[List[Dict]]:
        """
        Get historical stock data
        Periods: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
        """
        try:
            # Rate limit before making API call
            rate_limiter.wait_if_needed()
            
            stock = yf.Ticker(symbol.upper())
            hist = stock.history(period=period)
            
            # Convert DataFrame to list of dictionaries
            history_data = []
            for date, row in hist.iterrows():
                history_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                    "volume": int(row["Volume"])
                })
            
            return history_data
        except Exception as e:
            print(f"Error fetching stock history for {symbol}: {str(e)}")
            return None
    
    @staticmethod
    def search_stocks(query: str, limit: int = 10) -> List[Dict]:
        """
        Search for stocks by symbol or name
        Note: This is a simple implementation. For production, consider using a dedicated search API
        """
        try:
            # Common stock symbols with names (fallback data to avoid rate limiting)
            stock_data = {
                "AAPL": "Apple Inc.",
                "MSFT": "Microsoft Corporation",
                "GOOGL": "Alphabet Inc.",
                "AMZN": "Amazon.com Inc.",
                "META": "Meta Platforms Inc.",
                "TSLA": "Tesla Inc.",
                "NVDA": "NVIDIA Corporation",
                "JPM": "JPMorgan Chase & Co.",
                "V": "Visa Inc.",
                "WMT": "Walmart Inc.",
                "JNJ": "Johnson & Johnson",
                "PG": "Procter & Gamble Co.",
                "MA": "Mastercard Inc.",
                "HD": "The Home Depot Inc.",
                "DIS": "The Walt Disney Company",
                "BAC": "Bank of America Corp.",
                "NFLX": "Netflix Inc.",
                "ADBE": "Adobe Inc.",
                "CRM": "Salesforce Inc.",
                "PYPL": "PayPal Holdings Inc.",
                "INTC": "Intel Corporation",
                "CSCO": "Cisco Systems Inc.",
                "PFE": "Pfizer Inc.",
                "KO": "The Coca-Cola Company",
                "PEP": "PepsiCo Inc.",
                "TMO": "Thermo Fisher Scientific Inc.",
                "ABBV": "AbbVie Inc.",
                "NKE": "NIKE Inc.",
                "MRK": "Merck & Co. Inc.",
                "AVGO": "Broadcom Inc.",
                "COST": "Costco Wholesale Corporation",
                "DHR": "Danaher Corporation",
                "TXN": "Texas Instruments Inc."
            }
            
            query_upper = query.upper()
            matching_stocks = []
            
            for symbol, name in stock_data.items():
                # Check if we've reached the limit
                if len(matching_stocks) >= limit:
                    break
                
                # Check if query matches the symbol or company name
                if query_upper in symbol or query_upper in name.upper():
                    # Use fallback data to avoid rate limiting issues
                    matching_stocks.append({
                        "symbol": symbol,
                        "name": name,
                        "price": 0,  # Price will be loaded when user clicks on the stock
                        "change": 0
                    })
            
            return matching_stocks
        except Exception as e:
            print(f"Error searching stocks: {str(e)}")
            return []
    
    @staticmethod
    def get_trending_stocks() -> List[Dict]:
        """Get trending/popular stocks with caching"""
        # Check cache first (30 minute TTL to reduce API calls)
        cache_key = "trending_stocks"
        cached_data = cache.get(cache_key)
        if cached_data:
            print(f"Cache HIT for trending stocks")
            return cached_data
        
        print(f"Cache MISS for trending stocks - fetching from API")
        
        try:
            # Popular tech and major stocks
            trending_symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX"]
            trending_stocks = []
            
            for symbol in trending_symbols:
                try:
                    # Use fallback data instead of making API calls
                    stock_info = StockService.get_stock_info(symbol)
                    if stock_info:
                        trending_stocks.append({
                            "symbol": symbol,
                            "name": stock_info.get("name", symbol),
                            "price": stock_info.get("currentPrice", 0),
                            "change": stock_info.get("dividendYield", 0),
                            "volume": stock_info.get("volume", 0)
                        })
                except:
                    continue
            
            # Cache for 30 minutes (1800 seconds)
            cache.set(cache_key, trending_stocks, ttl_seconds=1800)
            return trending_stocks
        except Exception as e:
            print(f"Error fetching trending stocks: {str(e)}")
            return []
    
    @staticmethod
    def calculate_basic_metrics(symbol: str) -> Optional[Dict]:
        """Calculate basic stock metrics and indicators"""
        try:
            # Rate limit before making API call
            rate_limiter.wait_if_needed()
            
            stock = yf.Ticker(symbol.upper())
            hist = stock.history(period="6mo")
            info = stock.info
            
            if hist.empty:
                return None
            
            # Calculate moving averages
            hist['MA50'] = hist['Close'].rolling(window=50).mean()
            hist['MA200'] = hist['Close'].rolling(window=200).mean()
            
            current_price = info.get("currentPrice", info.get("regularMarketPrice", 0))
            ma50 = hist['MA50'].iloc[-1] if len(hist) >= 50 else None
            ma200 = hist['MA200'].iloc[-1] if len(hist) >= 200 else None
            
            # Simple trend analysis
            trend = "neutral"
            if ma50 and ma200:
                if ma50 > ma200:
                    trend = "bullish"
                elif ma50 < ma200:
                    trend = "bearish"
            
            return {
                "symbol": symbol.upper(),
                "currentPrice": current_price,
                "ma50": float(ma50) if ma50 else None,
                "ma200": float(ma200) if ma200 else None,
                "trend": trend,
                "volatility": float(hist['Close'].pct_change().std()) if len(hist) > 1 else 0
            }
        except Exception as e:
            print(f"Error calculating metrics for {symbol}: {str(e)}")
            return None
