import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
import google.generativeai as genai

router = APIRouter(prefix="/api/ai-insights", tags=["ai-insights"])

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

class AIInsightsRequest(BaseModel):
    message: str
    watchlist: List[str] = []
    userEmail: str = ""
    conversationHistory: List[dict] = []

@router.post("")
async def get_ai_insights(request: AIInsightsRequest):
    """
    Get AI insights about stocks using Google Gemini
    """
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Gemini API key not configured")
    
    try:
        # Build context with watchlist and user data
        context = f"""You are an expert investment advisor specializing in S&P 500 stocks.
        
User Information:
- Email: {request.userEmail if request.userEmail else 'Not provided'}
- Watchlist: {', '.join(request.watchlist) if request.watchlist else 'Empty'}

Guidelines:
1. Only provide advice about stocks in the S&P 500 universe
2. If a question is not about stocks or investments, politely redirect to stock-related topics
3. Use the user's watchlist data when providing personalized insights
4. Be concise but informative in your responses
5. Always include relevant data points or reasoning for your analysis
6. Do not provide financial advice that could be construed as guaranteed returns

Current request: {request.message}"""

        # Initialize the Gemini model - use gemini-2.5-flash which is available
        model = genai.GenerativeModel(model_name="gemini-2.5-flash")

        # Generate response
        response = model.generate_content(context)
        
        if not response or not response.text:
            raise HTTPException(status_code=500, detail="Failed to generate response")

        return {
            "response": response.text
        }

    except Exception as e:
        print(f"Error in AI insights: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating AI response: {str(e)}")
