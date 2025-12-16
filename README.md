# FinFreedom

A full-stack stock analysis platform combining a Next.js frontend with a FastAPI backend to deliver real-time market data, technical indicators, and ML-powered recommendations.

## Overview
- Frontend: Next.js, React, TypeScript, Tailwind CSS, Firebase Authentication.
- Backend: FastAPI, Yahoo Finance integration, technical metrics, and endpoints for search, trending, and detailed stock data.
- ML: Gradient Boosting and Random Forest models (batch and live analysis workflows).

## Key Features
- Stock search with autocomplete and detailed symbol pages.
- Real-time prices, technical indicators (RSI, MACD, Bollinger Bands, moving averages), and confidence scoring.
- AI-powered recommendations and historical price analysis.
- Secure authentication with protected dashboard routes.

## Project Structure
- Backend: [backend/README.md](backend/README.md)
- Frontend: [frontend/README.md](frontend/README.md)
- Quick start and run guides: [QUICK_START.md](QUICK_START.md), [RUNNING_GUIDE.md](RUNNING_GUIDE.md)
- Implementation summaries: [PROJECT_COMPLETE.md](PROJECT_COMPLETE.md), [COMPLETE_IMPLEMENTATION.md](COMPLETE_IMPLEMENTATION.md), [frontend/IMPLEMENTATION_SUMMARY.md](frontend/IMPLEMENTATION_SUMMARY.md)

## Prerequisites
- Node.js (for frontend)
- Python 3.9+ (for backend)
- Firebase project for authentication (update `.env.local` in frontend)
- Yahoo Finance access (handled via `yfinance` in backend)

## Setup
1) Backend  
   ```bash
   cd backend
   pip install -r requirements.txt
   cp .env.example .env  # if provided; otherwise configure environment variables
   ```
2) Frontend  
   ```bash
   cd frontend
   npm install
   cp .env.local.example .env.local  # if provided; otherwise add Firebase credentials
   ```

## Running
- Backend  
  ```bash
  cd backend
  python3 main.py
  ```
  Docs available at http://localhost:8000/docs

- Frontend  
  ```bash
  cd frontend
  npm run dev
  ```
  App available at http://localhost:3000

## Testing
- Backend (example):  
  ```bash
  cd backend
  python3 -m pytest
  ```
- Frontend (example):  
  ```bash
  cd frontend
  npm test
  ```

## Useful References
- Backend API details and endpoints: [backend/README.md](backend/README.md)
- Frontend setup and usage: [frontend/SETUP.md](frontend/SETUP.md), [frontend/COMPLETE.md](frontend/COMPLETE.md)
- Verification and run instructions: [RUN_VERIFICATION.md](RUN_VERIFICATION.md), [RATE_LIMIT_TROUBLESHOOTING.md](RATE_LIMIT_TROUBLESHOOTING.md)

## Next Steps
- Integrate additional ML models or improve recommendation logic.
- Add caching, database storage, and watchlists.
- Expand test coverage for routes, services, and frontend components.