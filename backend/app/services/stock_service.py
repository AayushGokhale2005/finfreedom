import yfinance as yf
from typing import Optional, Dict, List
import pandas as pd
from datetime import datetime, timedelta

class StockService:
    """Service for fetching stock data from Yahoo Finance"""
    
    @staticmethod
    def get_stock_info(symbol: str) -> Optional[Dict]:
        """Get detailed information about a stock"""
        try:
            stock = yf.Ticker(symbol.upper())
            info = stock.info
            
            return {
                "symbol": symbol.upper(),
                "name": info.get("longName", "N/A"),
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
        except Exception as e:
            print(f"Error fetching stock info for {symbol}: {str(e)}")
            return None
    
    @staticmethod
    def get_stock_history(symbol: str, period: str = "1mo") -> Optional[List[Dict]]:
        """
        Get historical stock data
        Periods: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
        """
        try:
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
            # Common stock symbols (you can expand this list or use a database)
            common_stocks = [
                "AAPL", "MSFT", "GOOGL", "AMZN", "META", "TSLA", "NVDA", "JPM",
                "V", "WMT", "JNJ", "PG", "MA", "HD", "DIS", "BAC", "NFLX",
                "ADBE", "CRM", "PYPL", "INTC", "CSCO", "PFE", "KO", "PEP",
                "TMO", "ABBV", "NKE", "MRK", "AVGO", "COST", "DHR", "TXN"
            ]
            
            query_upper = query.upper()
            matching_stocks = []
            
            for symbol in common_stocks:
                if query_upper in symbol or len(matching_stocks) >= limit:
                    if len(matching_stocks) >= limit:
                        break
                    
                    try:
                        stock = yf.Ticker(symbol)
                        info = stock.info
                        matching_stocks.append({
                            "symbol": symbol,
                            "name": info.get("longName", symbol),
                            "price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                            "change": info.get("regularMarketChangePercent", 0)
                        })
                    except:
                        continue
            
            return matching_stocks
        except Exception as e:
            print(f"Error searching stocks: {str(e)}")
            return []
    
    @staticmethod
    def get_trending_stocks() -> List[Dict]:
        """Get trending/popular stocks"""
        try:
            # Popular tech and major stocks
            trending_symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX"]
            trending_stocks = []
            
            for symbol in trending_symbols:
                try:
                    stock = yf.Ticker(symbol)
                    info = stock.info
                    trending_stocks.append({
                        "symbol": symbol,
                        "name": info.get("longName", symbol),
                        "price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                        "change": info.get("regularMarketChangePercent", 0),
                        "volume": info.get("volume", 0)
                    })
                except:
                    continue
            
            return trending_stocks
        except Exception as e:
            print(f"Error fetching trending stocks: {str(e)}")
            return []
    
    @staticmethod
    def calculate_basic_metrics(symbol: str) -> Optional[Dict]:
        """Calculate basic stock metrics and indicators"""
        try:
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
