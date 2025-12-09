"""
Backtesting Module for Portfolio Performance Evaluation
Integrated with Probabilistic Trading System
- Uses probability-based predictions
- Includes market regime detection
- Walk-forward validation
- Transaction costs & slippage
"""

import numpy as np
import pandas as pd
import os
import sys
import joblib
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from data_cleaning import load_and_clean_dataset
from probabilistic_trading import (
    detect_market_regime, 
    ProbabilisticPredictor,
    compute_ATR
)
from decision_maker import ModelDecisionMaker


def create_lag_features(data, n_lags=3):
    """Create lagged features for time series"""
    df_lags = pd.DataFrame(data)
    for lag in range(1, n_lags + 1):
        for col in df_lags.columns:
            df_lags[f'{col}_lag_{lag}'] = df_lags[col].shift(lag)
    return df_lags.dropna()


class BacktestEngine:
    """
    Backtesting engine to evaluate portfolio performance
    Simulates trading based on probabilistic ML model predictions
    Includes market regime detection and transaction costs
    """
    
    def __init__(self, 
                 model_dir='ML',
                 data_dir='training_data',
                 initial_capital=100000.0,
                 position_size=0.1,
                 transaction_cost=0.001,
                 slippage=0.0005,
                 stop_loss=0.05,
                 take_profit=0.10,
                 use_decision_maker=True):
        """
        Initialize backtesting engine
        
        :param model_dir: Directory containing trained models
        :param data_dir: Directory containing historical data
        :param initial_capital: Starting capital ($)
        :param position_size: Fraction of capital per position (0.1 = 10%)
        :param transaction_cost: Transaction cost as fraction (0.001 = 0.1%)
        :param slippage: Slippage as fraction (0.0005 = 0.05%)
        :param stop_loss: Stop loss threshold as fraction (0.05 = 5%)
        :param take_profit: Take profit threshold as fraction (0.10 = 10%)
        :param use_decision_maker: Use intelligent model selection (default: True)
        """
        self.model_dir = model_dir
        self.data_dir = data_dir
        self.initial_capital = initial_capital
        self.position_size = position_size
        self.transaction_cost = transaction_cost
        self.slippage = slippage
        self.stop_loss = stop_loss
        self.take_profit = take_profit
        self.use_decision_maker = use_decision_maker
        
        self.predictor = ProbabilisticPredictor(model_dir)
        self.decision_maker = ModelDecisionMaker(model_dir) if use_decision_maker else None
        self.scaler = StandardScaler()
    
    def load_models(self):
        """Models loaded via ProbabilisticPredictor"""
        pass
    
    def prepare_features(self, df, n_lags=3):
        """
        Prepare features with lagged values
        
        :param df: DataFrame with technical indicators
        :param n_lags: Number of lag periods
        :return: Feature matrix
        """
        feature_cols = [
            'RSI', 'MACD', 'Signal', 'MACD_Hist',
            'SMA_20', 'SMA_50', 'SMA_200',
            'BB_upper', 'BB_middle', 'BB_lower',
            'Volume', 'Price_Change'
        ]
        
        # Get features
        X = df[feature_cols].values
        
        # Normalize
        X_normalized = self.scaler.fit_transform(X)
        
        # Create lag features
        df_lagged = create_lag_features(X_normalized, n_lags)
        
        return df_lagged.values, df.index[n_lags:]
    
    def make_predictions(self, X, ticker=None, regime='UNKNOWN'):
        """
        Make probability-based predictions using intelligent model selection
        
        :param X: Feature matrix
        :param ticker: Stock ticker for model selection
        :param regime: Market regime for context-aware selection
        :return: Probabilities, selected model, and weights
        """
        if self.use_decision_maker and ticker and self.decision_maker:
            # Use intelligent model selection
            predictions, probabilities, model_used, weights = self.decision_maker.predict_with_best_model(
                X, ticker, regime
            )
            return probabilities, model_used, weights
        else:
            # Use standard ensemble
            probabilities = self.predictor.get_probability_of_gain(X)
            
            if probabilities is None:
                raise ValueError("Models not loaded")
            
            return probabilities, 'ensemble', None
    
    def calculate_future_returns(self, df, indices, horizon=5):
        """
        Calculate actual future returns for each prediction point
        
        :param df: DataFrame with price data
        :param indices: Valid indices after lag feature creation
        :param horizon: Days to look ahead
        :return: Array of actual returns
        """
        returns = []
        
        for idx in indices:
            # Convert to integer position if needed
            if hasattr(idx, 'item'):
                idx = int(idx)
            
            try:
                idx_pos = df.index.get_loc(idx)
            except (KeyError, AttributeError):
                idx_pos = idx
            
            if idx_pos + horizon < len(df):
                current_price = df.iloc[idx_pos]['Close']
                future_price = df.iloc[idx_pos + horizon]['Close']
                ret = (future_price - current_price) / current_price
                returns.append(ret)
            else:
                returns.append(np.nan)
        
        return np.array(returns)
    
    def backtest_ticker(self, ticker, train_split=0.8):
        """
        Backtest a single ticker with probabilistic signals
        
        :param ticker: Stock ticker symbol
        :param train_split: Fraction of data for training period
        :return: Dictionary with backtest results
        """
        print(f"\n{'='*70}")
        print(f"Backtesting {ticker} (Probabilistic System)")
        print(f"{'='*70}")
        
        # Load data
        try:
            df = load_and_clean_dataset(ticker, self.data_dir)
            print(f"+ Loaded {len(df)} data points")
        except Exception as e:
            print(f"X Error loading {ticker}: {e}")
            return None
        
        # Detect market regime
        df['Regime'] = detect_market_regime(df)
        print(f"+ Detected market regimes (Bull/Bear/Sideways)")
        
        # Prepare features
        X, valid_indices = self.prepare_features(df)
        print(f"+ Prepared {X.shape[0]} feature samples")
        
        # Split into train/test periods
        split_idx = int(len(X) * train_split)
        X_test = X[split_idx:]
        test_indices = list(valid_indices[split_idx:])
        regimes = df['Regime'].iloc[split_idx:].values
        
        print(f"+ Testing on {len(X_test)} samples ({100*(1-train_split):.0f}% of data)")
        
        # Make probability predictions with decision maker
        if self.use_decision_maker and self.decision_maker:
            probabilities = []
            models_used = []
            
            for i in range(len(X_test)):
                regime = regimes[i] if i < len(regimes) else 'UNKNOWN'
                prob, model_used, weights = self.make_predictions(
                    X_test[i:i+1], ticker, regime
                )
                probabilities.append(prob[0] if hasattr(prob, '__iter__') else prob)
                models_used.append(model_used)
            
            probabilities = np.array(probabilities)
            print(f"+ Using intelligent model selection (Decision Maker)")
            print(f"  Models used: RF={models_used.count('rf')}, GB={models_used.count('gb')}, "
                  f"NN={models_used.count('nn')}, Ensemble={models_used.count('ensemble')}")
        else:
            probabilities, model_used, weights = self.make_predictions(X_test, ticker)
            models_used = [model_used] * len(probabilities)
            print(f"+ Using standard ensemble prediction")
        
        # Simulate trading with regime awareness
        trades = self.simulate_trades_probabilistic(
            df, test_indices, probabilities, ticker, models_used
        )
        
        # Calculate metrics
        metrics = self.calculate_metrics(trades, probabilities)
        metrics['ticker'] = ticker
        
        self.print_results(metrics)
        
        return {
            'ticker': ticker,
            'metrics': metrics,
            'trades': trades,
            'probabilities': probabilities
        }
    
    def simulate_trades_probabilistic(self, df, indices, probabilities, ticker=None, models_used=None):
        """
        Simulate trading based on probabilistic signals with regime detection
        Includes stop loss, take profit, transaction costs, and model performance tracking
        
        :param df: Full DataFrame with Regime column
        :param indices: Test period indices
        :param probabilities: Prediction probabilities (0-1)
        :param ticker: Stock ticker for performance tracking
        :param models_used: List of models used for each prediction
        :return: List of trade dictionaries
        """
        trades = []
        total_cost = self.transaction_cost + self.slippage
        
        # Align indices and probabilities
        min_len = min(len(indices), len(probabilities))
        indices = indices[:min_len]
        probabilities = probabilities[:min_len]
        
        if models_used:
            models_used = models_used[:min_len]
        
        for i, idx in enumerate(indices):
            prob = probabilities[i]
            
            # Get regime-adjusted signal
            try:
                if hasattr(idx, 'item'):
                    idx_pos = int(idx)
                else:
                    idx_pos = idx
                
                if idx_pos >= len(df):
                    continue
                    
                regime = df.iloc[idx_pos]['Regime']
                signal, _ = self.predictor.regime_adjusted_signal(prob, regime)
            except (KeyError, IndexError):
                continue
            
            # Skip neutral signals
            if signal == 'NEUTRAL':
                continue
            
            # Get entry price
            try:
                entry_price = df.iloc[idx_pos]['Close']
            except (KeyError, IndexError):
                continue
            
            # Determine position type
            if signal in ['BUY', 'STRONG_BUY']:
                position = 'LONG'
                direction = 1
            elif signal in ['SELL', 'STRONG_SELL']:
                position = 'SHORT'
                direction = -1
            else:
                continue
            
            # Simulate holding with stops (5 days max)
            exit_reason = 'HOLD_COMPLETE'
            position_return = 0
            exit_price = entry_price
            exit_day = 0
            
            for day in range(1, 6):
                if idx_pos + day >= len(df):
                    break
                
                current_price = df.iloc[idx_pos + day]['Close']
                high_price = df.iloc[idx_pos + day]['High']
                low_price = df.iloc[idx_pos + day]['Low']
                
                if direction == 1:  # LONG
                    high_return = (high_price - entry_price) / entry_price
                    low_return = (low_price - entry_price) / entry_price
                    eod_return = (current_price - entry_price) / entry_price
                    
                    if high_return >= self.take_profit:
                        position_return = self.take_profit - total_cost
                        exit_price = entry_price * (1 + self.take_profit)
                        exit_reason = 'TAKE_PROFIT'
                        exit_day = day
                        break
                    elif low_return <= -self.stop_loss:
                        position_return = -self.stop_loss - total_cost
                        exit_price = entry_price * (1 - self.stop_loss)
                        exit_reason = 'STOP_LOSS'
                        exit_day = day
                        break
                    elif day == 5:
                        position_return = eod_return - total_cost
                        exit_price = current_price
                        exit_day = day
                        
                else:  # SHORT
                    high_return = (entry_price - high_price) / entry_price
                    low_return = (entry_price - low_price) / entry_price
                    eod_return = (entry_price - current_price) / entry_price
                    
                    if low_return >= self.take_profit:
                        position_return = self.take_profit - total_cost
                        exit_price = entry_price * (1 - self.take_profit)
                        exit_reason = 'TAKE_PROFIT'
                        exit_day = day
                        break
                    elif high_return <= -self.stop_loss:
                        position_return = -self.stop_loss - total_cost
                        exit_price = entry_price * (1 + self.stop_loss)
                        exit_reason = 'STOP_LOSS'
                        exit_day = day
                        break
                    elif day == 5:
                        position_return = eod_return - total_cost
                        exit_price = current_price
                        exit_day = day
            
            # Determine actual outcome for model performance tracking
            actual_outcome = 1 if position_return > 0 else 0
            predicted_outcome = 1 if signal in ['BUY', 'STRONG_BUY'] else 0
            model_used = models_used[i] if models_used and i < len(models_used) else 'unknown'
            
            # Update decision maker with actual outcome
            if self.use_decision_maker and self.decision_maker and ticker:
                self.decision_maker.update_performance(
                    ticker, model_used, regime, predicted_outcome, actual_outcome
                )
            
            trade = {
                'date': df.index[idx_pos] if idx_pos < len(df.index) else idx_pos,
                'entry_price': entry_price,
                'exit_price': exit_price,
                'position': position,
                'probability': prob,
                'regime': regime,
                'signal': signal,
                'position_return': position_return,
                'exit_reason': exit_reason,
                'hold_days': exit_day,
                'model_used': model_used,
                'actual_outcome': actual_outcome,
                'predicted_outcome': predicted_outcome
            }
            
            trades.append(trade)
        
        return trades
    
    def calculate_metrics(self, trades, probabilities):
        """
        Calculate performance metrics from trades
        
        :param trades: List of trade dictionaries
        :param probabilities: All probability predictions
        :return: Dictionary of metrics
        """
        if not trades:
            return {
                'total_trades': 0,
                'long_trades': 0,
                'short_trades': 0,
                'total_return': 0.0,
                'avg_return': 0.0,
                'win_rate': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'stop_losses': 0,
                'take_profits': 0,
                'avg_hold_days': 0,
                'avg_probability': 0.5
            }
        
        # Extract returns from trades
        returns = [t['position_return'] for t in trades]
        
        # Total and average return
        total_return = sum(returns) * self.position_size
        avg_return = np.mean(returns)
        
        # Win rate
        wins = sum(1 for r in returns if r > 0)
        win_rate = wins / len(returns) if len(returns) > 0 else 0
        
        # Stop loss and take profit stats
        stop_losses = sum(1 for t in trades if t.get('exit_reason') == 'STOP_LOSS')
        take_profits = sum(1 for t in trades if t.get('exit_reason') == 'TAKE_PROFIT')
        avg_hold_days = np.mean([t.get('hold_days', 0) for t in trades]) if trades else 0
        
        # Sharpe ratio
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe_ratio = (np.mean(returns) / np.std(returns)) * np.sqrt(252 / 5)
        else:
            sharpe_ratio = 0
        
        # Max drawdown
        cumulative = np.cumsum(returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max)
        max_drawdown = np.min(drawdown) if len(drawdown) > 0 else 0
        
        # Average probability of trades
        avg_probability = np.mean([t.get('probability', 0.5) for t in trades])
        
        return {
            'total_trades': len(trades),
            'long_trades': sum(1 for t in trades if t['position'] == 'LONG'),
            'short_trades': sum(1 for t in trades if t['position'] == 'SHORT'),
            'total_return': total_return * 100,
            'avg_return': avg_return * 100,
            'win_rate': win_rate * 100,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown * self.position_size * 100,
            'stop_losses': stop_losses,
            'take_profits': take_profits,
            'avg_hold_days': avg_hold_days,
            'best_trade': max(returns) * 100 if returns else 0,
            'worst_trade': min(returns) * 100 if returns else 0,
            'avg_probability': avg_probability
        }
    
    def print_results(self, metrics):
        """Pretty print backtest results"""
        print(f"\n{'-'*70}")
        print("BACKTEST RESULTS")
        print(f"{'-'*70}")
        print(f"Total Trades:          {metrics['total_trades']}")
        print(f"  Long Positions:      {metrics['long_trades']}")
        print(f"  Short Positions:     {metrics['short_trades']}")
        print(f"\nPerformance:")
        print(f"  Total Return:        {metrics['total_return']:+.2f}%")
        print(f"  Avg Return/Trade:    {metrics['avg_return']:+.2f}%")
        print(f"  Win Rate:            {metrics['win_rate']:.2f}%")
        print(f"  Best Trade:          {metrics['best_trade']:+.2f}%")
        print(f"  Worst Trade:         {metrics['worst_trade']:+.2f}%")
        print(f"\nRisk Management:")
        print(f"  Stop Losses Hit:     {metrics['stop_losses']}")
        print(f"  Take Profits Hit:    {metrics['take_profits']}")
        print(f"  Avg Hold Period:     {metrics['avg_hold_days']:.1f} days")
        print(f"\nRisk Metrics:")
        print(f"  Sharpe Ratio:        {metrics['sharpe_ratio']:.2f}")
        print(f"  Max Drawdown:        {metrics['max_drawdown']:.2f}%")
        print(f"\nModel Performance:")
        print(f"  Avg Probability:     {metrics['avg_probability']:.2%}")
        print(f"{'-'*70}\n")
    
    def backtest_portfolio(self, tickers):
        """
        Backtest multiple tickers as a portfolio
        
        :param tickers: List of ticker symbols
        :return: Dictionary with portfolio results
        """
        print(f"\n{'='*70}")
        print(f"PORTFOLIO BACKTEST - {len(tickers)} Stocks (Probabilistic System)")
        print(f"Initial Capital: ${self.initial_capital:,.2f}")
        print(f"Position Size: {self.position_size*100:.0f}% per trade")
        print(f"Stop Loss: {self.stop_loss*100:.0f}% | Take Profit: {self.take_profit*100:.0f}%")
        print(f"Transaction Cost: {self.transaction_cost*100:.2f}% | Slippage: {self.slippage*100:.2f}%")
        print(f"{'='*70}\n")
        
        results = []
        
        for ticker in tickers:
            result = self.backtest_ticker(ticker)
            if result:
                results.append(result)
        
        # Calculate portfolio metrics
        portfolio_metrics = self.calculate_portfolio_metrics(results)
        self.print_portfolio_summary(portfolio_metrics, results)
        
        # Save decision maker history
        if self.use_decision_maker and self.decision_maker:
            self.decision_maker.save_history()
            print("\n" + "="*70)
            print("MODEL SELECTION PERFORMANCE")
            print("="*70)
            self.decision_maker.print_performance_report()
        
        return {
            'individual_results': results,
            'portfolio_metrics': portfolio_metrics,
            'decision_maker': self.decision_maker if self.use_decision_maker else None
        }
    
    def calculate_portfolio_metrics(self, results):
        """Calculate aggregate portfolio metrics"""
        if not results:
            return {}
        
        total_trades = sum(r['metrics']['total_trades'] for r in results)
        total_return = sum(r['metrics']['total_return'] for r in results)
        avg_win_rate = np.mean([r['metrics']['win_rate'] for r in results])
        avg_sharpe = np.mean([r['metrics']['sharpe_ratio'] for r in results])
        avg_probability = np.mean([r['metrics']['avg_probability'] for r in results])
        
        # Portfolio return (assuming equal allocation)
        portfolio_return = total_return / len(results)
        
        # Final capital
        final_capital = self.initial_capital * (1 + portfolio_return / 100)
        profit = final_capital - self.initial_capital
        
        return {
            'num_stocks': len(results),
            'total_trades': total_trades,
            'portfolio_return': portfolio_return,
            'final_capital': final_capital,
            'profit': profit,
            'avg_win_rate': avg_win_rate,
            'avg_sharpe_ratio': avg_sharpe,
            'avg_probability': avg_probability,
            'best_stock': max(results, key=lambda x: x['metrics']['total_return']),
            'worst_stock': min(results, key=lambda x: x['metrics']['total_return'])
        }
    
    def print_portfolio_summary(self, portfolio_metrics, results):
        """Print portfolio summary"""
        if not portfolio_metrics:
            print("\nX No portfolio results to display")
            return
        
        print(f"\n{'='*70}")
        print("PORTFOLIO SUMMARY")
        print(f"{'='*70}")
        print(f"Number of Stocks:      {portfolio_metrics['num_stocks']}")
        print(f"Total Trades:          {portfolio_metrics['total_trades']}")
        print(f"\nCapital:")
        print(f"  Initial:             ${self.initial_capital:,.2f}")
        print(f"  Final:               ${portfolio_metrics['final_capital']:,.2f}")
        print(f"  Profit/Loss:         ${portfolio_metrics['profit']:+,.2f}")
        print(f"  Return:              {portfolio_metrics['portfolio_return']:+.2f}%")
        print(f"\nAverage Metrics:")
        print(f"  Win Rate:            {portfolio_metrics['avg_win_rate']:.2f}%")
        print(f"  Sharpe Ratio:        {portfolio_metrics['avg_sharpe_ratio']:.2f}")
        print(f"  Avg Probability:     {portfolio_metrics['avg_probability']:.2%}")
        print(f"\nBest Performer:")
        print(f"  {portfolio_metrics['best_stock']['ticker']}: "
              f"{portfolio_metrics['best_stock']['metrics']['total_return']:+.2f}%")
        print(f"Worst Performer:")
        print(f"  {portfolio_metrics['worst_stock']['ticker']}: "
              f"{portfolio_metrics['worst_stock']['metrics']['total_return']:+.2f}%")
        print(f"{'='*70}\n")
        
        # Print individual stock results
        print(f"\nINDIVIDUAL STOCK PERFORMANCE:")
        print(f"{'-'*70}")
        print(f"{'Ticker':<8} {'Trades':<8} {'Return':<12} {'Win Rate':<10} {'Sharpe':<8}")
        print(f"{'-'*70}")
        
        # Sort by return
        sorted_results = sorted(results, key=lambda x: x['metrics']['total_return'], reverse=True)
        
        for r in sorted_results:
            m = r['metrics']
            print(f"{r['ticker']:<8} {m['total_trades']:<8} "
                  f"{m['total_return']:+10.2f}%  {m['win_rate']:>8.2f}%  {m['sharpe_ratio']:>6.2f}")
        print(f"{'-'*70}\n")
    
    def save_results(self, results, filename='backtest_results.csv'):
        """Save backtest results to CSV"""
        if not results or 'individual_results' not in results:
            print("X No results to save")
            return
        
        records = []
        for r in results['individual_results']:
            record = {'ticker': r['ticker']}
            record.update(r['metrics'])
            records.append(record)
        
        df = pd.DataFrame(records)
        df.to_csv(filename, index=False)
        print(f"+ Backtest results saved to {filename}")


def main():
    """Main execution function"""
    # Available tickers
    tickers = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META',
        'TSLA', 'NVDA', 'JPM', 'BAC', 'V'
    ]
    
    # Initialize backtest engine with decision maker and neural network
    engine = BacktestEngine(
        initial_capital=100000.0,
        position_size=0.1,  # 10% per position
        transaction_cost=0.001,  # 0.1% transaction cost
        slippage=0.0005,  # 0.05% slippage
        stop_loss=0.02,  # 5% stop loss
        take_profit=0.10,  # 10% take profit
        use_decision_maker=True  # Enable intelligent model selection
    )
    
    # Run portfolio backtest (now using probabilistic signals and regime detection)
    results = engine.backtest_portfolio(tickers)
    
    # Save results
    engine.save_results(results, 'backtest_results.csv')
    
    print("\n" + "="*70)
    print("BACKTEST COMPLETE")
    print("="*70)


if __name__ == "__main__":
    main()
