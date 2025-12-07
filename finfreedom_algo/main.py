"""
Complete Integration Pipeline
Combines feature calculation, recommendation system, and ML models
"""

import sys
from stock_feature_calculation import process_all_tickers, save_features_to_csv
from recommendation_system import StockRecommendationSystem
from ML.model import MLPipeline
from ML.prediction import RealTimePrediction
from get_stock_data import SP500_TICKERS


class AlgoTradingSystem:
    """Complete algorithmic trading system"""
    
    def __init__(self):
        self.recommender = StockRecommendationSystem()
        self.ml_predictor = RealTimePrediction()
        
    def full_analysis(self, ticker: str):
        """Run complete analysis pipeline for a ticker"""
        print(f"\n{'='*80}")
        print(f"COMPLETE ANALYSIS FOR {ticker}")
        print(f"{'='*80}\n")
        
        # Step 1: Compute features
        print("[Step 1/4] Computing Technical Features...")
        save_features_to_csv(ticker)
        print(f"✓ Features computed for {ticker}\n")
        
        # Step 2: Generate recommendation based on technical indicators
        print("[Step 2/4] Generating Technical Recommendation...")
        tech_rec = self.recommender.generate_recommendation(ticker)
        self.recommender.print_recommendation(tech_rec)
        
        # Step 3: Get ML predictions
        print("[Step 3/4] Running ML Model Predictions...")
        ml_pred = self.ml_predictor.predict_ticker(ticker)
        if ml_pred:
            self.ml_predictor.print_prediction(ml_pred)
        else:
            print("✗ ML predictions not available (models may not be trained)")
        
        # Step 4: Combined signal
        print("[Step 4/4] Combined Trading Signal...")
        self.print_combined_signal(ticker, tech_rec, ml_pred)
        
        return {
            'ticker': ticker,
            'technical_recommendation': tech_rec,
            'ml_prediction': ml_pred
        }
    
    def print_combined_signal(self, ticker: str, tech_rec: dict, ml_pred: dict):
        """Generate combined buy/sell signal"""
        print(f"{'='*80}")
        print(f"COMBINED TRADING SIGNAL - {ticker}")
        print(f"{'='*80}\n")
        
        # Technical Analysis Signal
        tech_signal = tech_rec['recommendation']
        tech_confidence = tech_rec['confidence']
        
        print(f"Technical Analysis:")
        print(f"  Signal: {tech_signal}")
        print(f"  Confidence: {tech_confidence*100:.1f}%")
        print(f"  Price: ${tech_rec['price']:.2f}")
        print(f"  24h Change: {tech_rec['price_change_pct']:.2f}%\n")
        
        # ML Prediction Signal
        if ml_pred and ml_pred['ensemble_prediction'] is not None:
            ml_signal = "BUY" if ml_pred['ensemble_prediction'] == 1 else "SELL"
            ml_confidence = ml_pred['ensemble_probability']
            
            print(f"Machine Learning Prediction:")
            print(f"  Signal: {ml_signal}")
            print(f"  Confidence: {ml_confidence*100:.1f}%")
            print(f"  LSTM: {ml_pred['lstm_probability']*100:.1f}%")
            print(f"  XGBoost: {ml_pred['xgboost_probability']*100:.1f}%\n")
            
            # Combined Decision
            signal_map = {'BUY': 1, 'SELL': 0, 'HOLD': 0.5}
            combined_score = (signal_map[tech_signal] + ml_signal == "BUY") / 2
            
            if combined_score >= 0.75:
                final_signal = "STRONG BUY"
            elif combined_score >= 0.6:
                final_signal = "BUY"
            elif combined_score <= 0.25:
                final_signal = "STRONG SELL"
            elif combined_score <= 0.4:
                final_signal = "SELL"
            else:
                final_signal = "HOLD"
        else:
            print("Machine Learning: Not available\n")
            final_signal = tech_signal
        
        print(f"{'─'*80}")
        print(f"FINAL RECOMMENDATION: {final_signal}")
        print(f"{'─'*80}\n")
    
    def portfolio_analysis(self, tickers: list = None, limit: int = 5):
        """Analyze multiple tickers"""
        if tickers is None:
            tickers = SP500_TICKERS[:limit]
        
        print(f"\n{'='*80}")
        print(f"PORTFOLIO ANALYSIS - {len(tickers)} STOCKS")
        print(f"{'='*80}\n")
        
        results = []
        for i, ticker in enumerate(tickers, 1):
            print(f"\n[{i}/{len(tickers)}] Analyzing {ticker}...")
            analysis = self.full_analysis(ticker)
            results.append(analysis)
        
        # Summary
        self.print_portfolio_summary(results)
        
        return results
    
    def print_portfolio_summary(self, results: list):
        """Print summary of portfolio analysis"""
        print(f"\n{'='*80}")
        print("PORTFOLIO SUMMARY")
        print(f"{'='*80}\n")
        
        buy_stocks = []
        sell_stocks = []
        hold_stocks = []
        
        for result in results:
            ticker = result['ticker']
            tech_rec = result['technical_recommendation']['recommendation']
            
            if tech_rec == 'BUY':
                buy_stocks.append((ticker, result['technical_recommendation']['confidence']))
            elif tech_rec == 'SELL':
                sell_stocks.append((ticker, result['technical_recommendation']['confidence']))
            else:
                hold_stocks.append((ticker, result['technical_recommendation']['confidence']))
        
        print("BUY RECOMMENDATIONS:")
        if buy_stocks:
            buy_stocks.sort(key=lambda x: x[1], reverse=True)
            for ticker, conf in buy_stocks:
                print(f"  • {ticker}: {conf*100:.1f}% confidence")
        else:
            print("  (None)")
        
        print("\nSELL RECOMMENDATIONS:")
        if sell_stocks:
            sell_stocks.sort(key=lambda x: x[1], reverse=True)
            for ticker, conf in sell_stocks:
                print(f"  • {ticker}: {conf*100:.1f}% confidence")
        else:
            print("  (None)")
        
        print("\nHOLD RECOMMENDATIONS:")
        if hold_stocks:
            hold_stocks.sort(key=lambda x: x[1], reverse=True)
            for ticker, conf in hold_stocks:
                print(f"  • {ticker}: {conf*100:.1f}% confidence")
        else:
            print("  (None)")
        
        print(f"\nTotal: {len(buy_stocks)} BUY | {len(sell_stocks)} SELL | {len(hold_stocks)} HOLD")
        print(f"{'='*80}\n")


def train_ml_models(tickers: list = None, limit: int = 3):
    """Train ML models on specified tickers"""
    if tickers is None:
        tickers = SP500_TICKERS[:limit]
    
    print(f"\n{'='*80}")
    print(f"TRAINING ML MODELS ON {len(tickers)} TICKERS")
    print(f"{'='*80}\n")
    
    pipeline = MLPipeline(lookback_period=60, forecast_period=5, price_threshold=2.0)
    
    for ticker in tickers:
        print(f"\nTraining on {ticker}...")
        success = pipeline.train_on_ticker(ticker)
        if not success:
            print(f"⚠ Failed to train on {ticker}")
    
    # Save models
    pipeline.save_models()
    
    print(f"\n{'='*80}")
    print("ML Training Complete!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Algorithmic Trading System")
    parser.add_argument('--mode', type=str, choices=['analyze', 'portfolio', 'train', 'full'],
                       default='analyze', help='Operation mode')
    parser.add_argument('--ticker', type=str, default='AAPL', help='Ticker symbol')
    parser.add_argument('--limit', type=int, default=5, help='Number of tickers to analyze')
    parser.add_argument('--tickers', type=str, help='Comma-separated list of tickers')
    
    args = parser.parse_args()
    
    system = AlgoTradingSystem()
    
    if args.mode == 'analyze':
        # Single ticker analysis
        system.full_analysis(args.ticker)
    
    elif args.mode == 'portfolio':
        # Portfolio analysis
        tickers = args.tickers.split(',') if args.tickers else None
        system.portfolio_analysis(tickers, args.limit)
    
    elif args.mode == 'train':
        # Train ML models
        tickers = args.tickers.split(',') if args.tickers else None
        train_ml_models(tickers, args.limit)
    
    elif args.mode == 'full':
        # Full analysis + training
        print("Starting full system initialization...")
        
        # Train models first
        train_ml_models(limit=3)
        
        # Analyze portfolio
        system.portfolio_analysis(limit=5)