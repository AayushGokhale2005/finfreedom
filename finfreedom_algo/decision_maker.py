"""
AI Model Decision Maker
Dynamically selects the best performing model based on:
- Historical accuracy per ticker
- Market regime performance
- Confidence calibration
- Ensemble weighting optimization
"""

import numpy as np
import pandas as pd
import joblib
import os
from collections import defaultdict
from sklearn.metrics import accuracy_score, roc_auc_score, brier_score_loss


class ModelDecisionMaker:
    """
    Intelligent model selector that chooses the best model based on:
    1. Historical performance tracking
    2. Market regime awareness
    3. Confidence calibration
    4. Dynamic ensemble weighting
    """
    
    def __init__(self, model_dir=None, history_file='model_performance_history.csv'):
        if model_dir is None:
            # Use absolute path based on this script's location
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_dir = os.path.join(script_dir, 'ML')
        self.model_dir = model_dir
        
        # Make history file path absolute too
        if not os.path.isabs(history_file):
            script_dir = os.path.dirname(os.path.abspath(__file__))
            history_file = os.path.join(script_dir, history_file)
        self.history_file = history_file
        
        self.rf_model = None
        self.gb_model = None
        self.nn_model = None
        
        # Performance tracking
        self.performance_history = defaultdict(lambda: {
            'rf': {'correct': 0, 'total': 0, 'regimes': defaultdict(lambda: {'correct': 0, 'total': 0})},
            'gb': {'correct': 0, 'total': 0, 'regimes': defaultdict(lambda: {'correct': 0, 'total': 0})},
            'nn': {'correct': 0, 'total': 0, 'regimes': defaultdict(lambda: {'correct': 0, 'total': 0})},
            'ensemble': {'correct': 0, 'total': 0, 'regimes': defaultdict(lambda: {'correct': 0, 'total': 0})}
        })
        
        self.load_models()
        self.load_history()
    
    def load_models(self):
        """Load all available models"""
        rf_path = os.path.join(self.model_dir, 'random_forest_model.pkl')
        gb_path = os.path.join(self.model_dir, 'gradient_boost_model.pkl')
        nn_path = os.path.join(self.model_dir, 'neural_network_model.pkl')
        
        try:
            if os.path.exists(rf_path):
                self.rf_model = joblib.load(rf_path)
                print(f"✓ Loaded Random Forest model")
        except Exception as e:
            print(f"✗ Error loading Random Forest: {e}")
        
        try:
            if os.path.exists(gb_path):
                self.gb_model = joblib.load(gb_path)
                print(f"✓ Loaded Gradient Boosting model")
        except Exception as e:
            print(f"✗ Error loading Gradient Boosting: {e}")
        
        try:
            if os.path.exists(nn_path):
                self.nn_model = joblib.load(nn_path)
                print(f"✓ Loaded Neural Network model")
        except Exception as e:
            print(f"✗ Error loading Neural Network: {e}")
    
    def load_history(self):
        """Load historical performance data"""
        if os.path.exists(self.history_file):
            try:
                df = pd.read_csv(self.history_file)
                # Reconstruct performance history from CSV
                for _, row in df.iterrows():
                    ticker = row['ticker']
                    model = row['model']
                    regime = row.get('regime', 'UNKNOWN')
                    
                    self.performance_history[ticker][model]['correct'] += row.get('correct', 0)
                    self.performance_history[ticker][model]['total'] += row.get('total', 0)
                    self.performance_history[ticker][model]['regimes'][regime]['correct'] += row.get('correct', 0)
                    self.performance_history[ticker][model]['regimes'][regime]['total'] += row.get('total', 0)
                
                print(f"✓ Loaded performance history from {self.history_file}")
            except Exception as e:
                print(f"⚠ Could not load history: {e}")
    
    def save_history(self):
        """Save performance history to CSV"""
        records = []
        for ticker, models in self.performance_history.items():
            for model_name, stats in models.items():
                # Overall stats
                if stats['total'] > 0:
                    records.append({
                        'ticker': ticker,
                        'model': model_name,
                        'regime': 'ALL',
                        'correct': stats['correct'],
                        'total': stats['total'],
                        'accuracy': stats['correct'] / stats['total']
                    })
                
                # Per-regime stats
                for regime, regime_stats in stats['regimes'].items():
                    if regime_stats['total'] > 0:
                        records.append({
                            'ticker': ticker,
                            'model': model_name,
                            'regime': regime,
                            'correct': regime_stats['correct'],
                            'total': regime_stats['total'],
                            'accuracy': regime_stats['correct'] / regime_stats['total']
                        })
        
        if records:
            df = pd.DataFrame(records)
            df.to_csv(self.history_file, index=False)
            print(f"✓ Saved performance history to {self.history_file}")
    
    def predict_all_models(self, X):
        """
        Get predictions from all models
        
        :param X: Feature matrix
        :return: Dictionary with predictions and probabilities from each model
        """
        predictions = {}
        
        if self.rf_model is not None:
            predictions['rf'] = {
                'pred': self.rf_model.predict(X),
                'prob': self.rf_model.predict_proba(X)[:, 1]
            }
        
        if self.gb_model is not None:
            predictions['gb'] = {
                'pred': self.gb_model.predict(X),
                'prob': self.gb_model.predict_proba(X)[:, 1]
            }
        
        if self.nn_model is not None:
            predictions['nn'] = {
                'pred': self.nn_model.predict(X),
                'prob': self.nn_model.predict_proba(X)[:, 1]
            }
        
        return predictions
    
    def get_model_accuracy(self, ticker, model_name, regime=None):
        """
        Get historical accuracy for a model on a specific ticker
        
        :param ticker: Stock ticker
        :param model_name: 'rf', 'gb', 'nn', or 'ensemble'
        :param regime: Optional market regime filter
        :return: Accuracy (0-1)
        """
        if ticker not in self.performance_history:
            return 0.33  # Default for new tickers (random baseline)
        
        stats = self.performance_history[ticker][model_name]
        
        if regime and regime in stats['regimes']:
            regime_stats = stats['regimes'][regime]
            if regime_stats['total'] > 0:
                return regime_stats['correct'] / regime_stats['total']
        
        if stats['total'] > 0:
            return stats['correct'] / stats['total']
        
        return 0.33  # Default if no history
    
    def select_best_model(self, ticker, regime='UNKNOWN', min_samples=10):
        """
        Select the best model for a given ticker and regime
        
        :param ticker: Stock ticker
        :param regime: Market regime
        :param min_samples: Minimum samples needed for reliable selection
        :return: Best model name ('rf', 'gb', 'nn', or 'ensemble')
        """
        accuracies = {}
        
        for model_name in ['rf', 'gb', 'nn', 'ensemble']:
            acc = self.get_model_accuracy(ticker, model_name, regime)
            
            # Check if we have enough samples
            if ticker in self.performance_history:
                total = self.performance_history[ticker][model_name]['total']
                if total < min_samples:
                    # Penalize models with insufficient data
                    acc *= (total / min_samples)
            
            accuracies[model_name] = acc
        
        best_model = max(accuracies, key=accuracies.get)
        best_accuracy = accuracies[best_model]
        
        return best_model, best_accuracy, accuracies
    
    def calculate_optimal_weights(self, ticker, regime='UNKNOWN'):
        """
        Calculate optimal ensemble weights based on historical performance
        
        :param ticker: Stock ticker
        :param regime: Market regime
        :return: Dictionary of weights for each model
        """
        accuracies = {}
        
        for model_name in ['rf', 'gb', 'nn']:
            acc = self.get_model_accuracy(ticker, model_name, regime)
            accuracies[model_name] = max(acc, 0.1)  # Minimum weight
        
        # Normalize to sum to 1
        total = sum(accuracies.values())
        weights = {k: v / total for k, v in accuracies.items()}
        
        return weights
    
    def predict_with_best_model(self, X, ticker, regime='UNKNOWN'):
        """
        Make prediction using the best performing model
        
        :param X: Feature matrix
        :param ticker: Stock ticker
        :param regime: Market regime
        :return: Prediction, probability, and model used
        """
        best_model, best_acc, all_acc = self.select_best_model(ticker, regime)
        
        predictions = self.predict_all_models(X)
        
        if best_model == 'ensemble':
            # Use weighted ensemble
            weights = self.calculate_optimal_weights(ticker, regime)
            ensemble_prob = 0
            
            for model_name, weight in weights.items():
                if model_name in predictions:
                    ensemble_prob += predictions[model_name]['prob'] * weight
            
            ensemble_pred = (ensemble_prob > 0.5).astype(int)
            
            return ensemble_pred, ensemble_prob, 'ensemble', weights
        else:
            # Use single best model
            if best_model in predictions:
                return (predictions[best_model]['pred'], 
                       predictions[best_model]['prob'],
                       best_model,
                       {best_model: 1.0})
            else:
                # Fallback to ensemble if best model unavailable
                return self.predict_with_best_model(X, ticker, regime)
    
    def update_performance(self, ticker, model_name, regime, prediction, actual):
        """
        Update performance tracking after prediction outcome is known
        
        :param ticker: Stock ticker
        :param model_name: Model used ('rf', 'gb', 'nn', 'ensemble')
        :param regime: Market regime
        :param prediction: Model prediction (0 or 1)
        :param actual: Actual outcome (0 or 1)
        """
        correct = 1 if prediction == actual else 0
        
        # Update overall stats
        self.performance_history[ticker][model_name]['correct'] += correct
        self.performance_history[ticker][model_name]['total'] += 1
        
        # Update regime-specific stats
        self.performance_history[ticker][model_name]['regimes'][regime]['correct'] += correct
        self.performance_history[ticker][model_name]['regimes'][regime]['total'] += 1
    
    def get_performance_summary(self, ticker=None):
        """
        Get performance summary for display
        
        :param ticker: Optional ticker filter
        :return: DataFrame with performance metrics
        """
        records = []
        
        tickers = [ticker] if ticker else self.performance_history.keys()
        
        for t in tickers:
            if t not in self.performance_history:
                continue
            
            for model_name in ['rf', 'gb', 'nn', 'ensemble']:
                stats = self.performance_history[t][model_name]
                
                if stats['total'] > 0:
                    accuracy = stats['correct'] / stats['total']
                    
                    records.append({
                        'ticker': t,
                        'model': model_name,
                        'accuracy': accuracy * 100,
                        'correct': stats['correct'],
                        'total': stats['total']
                    })
        
        if records:
            df = pd.DataFrame(records)
            df = df.sort_values(['ticker', 'accuracy'], ascending=[True, False])
            return df
        else:
            return pd.DataFrame()
    
    def print_performance_report(self, ticker=None):
        """Print detailed performance report"""
        df = self.get_performance_summary(ticker)
        
        if df.empty:
            print("\n⚠ No performance data available yet")
            return
        
        print("\n" + "="*70)
        print("MODEL PERFORMANCE REPORT")
        print("="*70)
        
        if ticker:
            print(f"\nTicker: {ticker}")
            ticker_df = df[df['ticker'] == ticker]
            print(f"\n{'Model':<15} {'Accuracy':<12} {'Correct':<10} {'Total':<10}")
            print("-"*70)
            
            for _, row in ticker_df.iterrows():
                print(f"{row['model']:<15} {row['accuracy']:>10.2f}%  {row['correct']:>8}  {row['total']:>8}")
        else:
            # Show top performers for each model across all tickers
            print("\nOverall Model Performance:")
            print("-"*70)
            
            for model in ['rf', 'gb', 'nn', 'ensemble']:
                model_df = df[df['model'] == model]
                if not model_df.empty:
                    avg_acc = model_df['accuracy'].mean()
                    total_pred = model_df['total'].sum()
                    total_correct = model_df['correct'].sum()
                    
                    print(f"\n{model.upper()}:")
                    print(f"  Average Accuracy: {avg_acc:.2f}%")
                    print(f"  Total Predictions: {total_pred}")
                    print(f"  Total Correct: {total_correct}")
        
        print("="*70 + "\n")
    
    def get_model_recommendation(self, ticker, regime='UNKNOWN'):
        """
        Get recommendation on which model to use
        
        :param ticker: Stock ticker
        :param regime: Market regime
        :return: Recommendation string
        """
        best_model, best_acc, all_acc = self.select_best_model(ticker, regime)
        
        recommendations = []
        recommendations.append(f"Best Model: {best_model.upper()}")
        recommendations.append(f"Expected Accuracy: {best_acc*100:.2f}%")
        recommendations.append(f"\nAll Model Accuracies:")
        
        for model, acc in sorted(all_acc.items(), key=lambda x: x[1], reverse=True):
            recommendations.append(f"  {model.upper()}: {acc*100:.2f}%")
        
        if best_model == 'ensemble':
            weights = self.calculate_optimal_weights(ticker, regime)
            recommendations.append(f"\nOptimal Ensemble Weights:")
            for model, weight in sorted(weights.items(), key=lambda x: x[1], reverse=True):
                recommendations.append(f"  {model.upper()}: {weight*100:.1f}%")
        
        return "\n".join(recommendations)


def main():
    """Test the decision maker"""
    decision_maker = ModelDecisionMaker()
    
    # Example: Show performance report
    decision_maker.print_performance_report()
    
    # Example: Get recommendation for a ticker
    ticker = 'AAPL'
    regime = 'BULL'
    
    print(f"\n{'='*70}")
    print(f"MODEL RECOMMENDATION FOR {ticker} ({regime} Market)")
    print(f"{'='*70}")
    print(decision_maker.get_model_recommendation(ticker, regime))
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
