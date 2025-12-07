from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class StockInfo(BaseModel):
    symbol: str
    name: str
    sector: str
    industry: str
    currentPrice: float
    previousClose: float
    open: float
    dayHigh: float
    dayLow: float
    volume: int
    marketCap: int
    pe: float
    eps: float
    dividendYield: float
    fiftyTwoWeekHigh: float
    fiftyTwoWeekLow: float
    avgVolume: int
    beta: float
    description: str
    website: str
    employees: int

class StockHistory(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int

class StockSearch(BaseModel):
    symbol: str
    name: str
    price: float
    change: float

class StockMetrics(BaseModel):
    symbol: str
    currentPrice: float
    ma50: Optional[float]
    ma200: Optional[float]
    trend: str
    volatility: float

class LoginRequest(BaseModel):
    token: str

class LoginResponse(BaseModel):
    message: str
    user_id: str
    email: Optional[str]
