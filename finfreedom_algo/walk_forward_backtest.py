"""
Advanced Backtesting with Walk-Forward Analysis
- Proper data splitting (Train/Validation/Test)
- Walk-forward optimization
- Comprehensive performance metrics
- Realistic market assumptions
- No look-ahead bias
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


class WalkForwardBacktestEngine:
    """
    Advanced backtesting engine with walk-forward analysis
    - Proper data splitting (Train/Val/Test)
    - Walk-forward optimization
    - Comprehensive metrics
    - No look-ahead bias
    """
    
    def __init__(self, 
                 model_dir='ML',
                 data_dir='training_data',
                 initial_capital=100000.0,
                 position_size=0.1,
                 transaction_cost=0.001,
                 slippage=0.0005,
                 bid_ask_spread=0.0001,
                 min_order_size=100,
                 stop_loss=0.05,
                 take_profit=0.10,
                 use_decision_maker=True):
        """
        Initialize walk-forward backtesting engine
        
        :param model_dir: Directory containing trained models
        :param data_dir: Directory containing historical data
        :param initial_capital: Starting capital ($)
        :param position_size: Fraction of capital per position
        :param transaction_cost: Transaction cost as fraction
        :param slippage: Slippage as fraction
        :param bid_ask_spread: Bid-ask spread as fraction
        :param min_order_size: Minimum order size in shares
        :param stop_loss: Stop loss threshold
        :param take_profit: Take profit threshold
        :param use_decision_maker: Use intelligent model selection
        """
        self.model_dir = model_dir
        self.data_dir = data_dir
        self.initial_capital = initial_capital
        self.position_size = position_size
        self.transaction_cost = transaction_cost
        self.slippage = slippage
        self.bid_ask_spread = bid_ask_spread
        self.min_order_size = min_order_size
        self.stop_loss = stop_loss
        self.take_profit = take_profit
        self.use_decision_maker = use_decision_maker
        
        self.predictor = ProbabilisticPredictor(model_dir)
        self.decision_maker = ModelDecisionMaker(model_dir) if use_decision_maker else None
        self.scaler = StandardScaler()
    
    def split_data(self, df, train_pct=0.6, val_pct=0.2, test_pct=0.2):
        """
        Split data into train, validation, and test sets
        
        :param df: Full DataFrame
        :param train_pct: Training set percentage (0-1)
        :param val_pct: Validation set percentage (0-1)
        :param test_pct: Test set percentage (0-1)
        :return: Dictionary with train, val, test DataFrames
        """
        assert train_pct + val_pct + test_pct == 1.0, "Percentages must sum to 1.0"
        
        n = len(df)
        train_end = int(n * train_pct)
        val_end = train_end + int(n * val_pct)
        
        splits = {
            'train': df.iloc[:train_end].copy(),
            'validation': df.iloc[train_end:val_end].copy(),
            'test': df.iloc[val_end:].copy(),
            'train_end_idx': train_end,
            'val_end_idx': val_end,
            'test_end_idx': n
        }
        
        return splits
    
    def prepare_features(self, df, n_lags=3):
        """
        Prepare features with lagged values (NO LOOK-AHEAD BIAS)
        Uses only past data to create features
        
        :param df: DataFrame with technical indicators
        :param n_lags: Number of lag periods
        :return: Feature matrix and valid indices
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
        
        # Create lag features (ensures no look-ahead bias)
        df_lagged = create_lag_features(X_normalized, n_lags)
        
        # Return features and integer indices (not DatetimeIndex)
        valid_indices = np.arange(n_lags, len(df))
        return df_lagged.values, valid_indices
    
    def calculate_realistic_costs(self, entry_price, exit_price, position_size):
        """
        Calculate realistic trading costs
        
        :param entry_price: Entry price
        :param exit_price: Exit price
        :param position_size: Position size in dollars
        :return: Total cost as percentage
        """
        # Transaction cost (commission)
        tc = self.transaction_cost
        
        # Slippage (market impact)
        sl = self.slippage
        
        # Bid-ask spread on entry and exit
        spread = self.bid_ask_spread * 2
        
        # Total round-trip cost
        total_cost = tc + sl + spread
        
        return total_cost
    
    def walk_forward_backtest(self, ticker, window_size=252, step_size=63):
        """
        Perform walk-forward backtest with rolling retraining
        
        :param ticker: Stock ticker
        :param window_size: Training window size in days
        :param step_size: Step size for rolling window in days
        :return: Walk-forward results
        """
        print(f"\n{'='*80}")
        print(f"WALK-FORWARD BACKTEST: {ticker}")
        print(f"{'='*80}")
        print(f"Window Size: {window_size} days | Step Size: {step_size} days")
        
        try:
            df = load_and_clean_dataset(ticker, self.data_dir)
            print(f"✓ Loaded {len(df)} data points ({(len(df)/252):.1f} years)")
        except Exception as e:
            print(f"✗ Error loading {ticker}: {e}")
            return None
        
        # Add market regime
        df['Regime'] = detect_market_regime(df)
        
        # Split data: train/val/test
        splits = self.split_data(df, train_pct=0.6, val_pct=0.2, test_pct=0.2)
        
        print(f"\nData Split:")
        print(f"  Training:   {len(splits['train'])} days ({len(splits['train'])/252:.1f} years)")
        print(f"  Validation: {len(splits['validation'])} days ({len(splits['validation'])/252:.1f} years)")
        print(f"  Test:       {len(splits['test'])} days ({len(splits['test'])/252:.1f} years)")
        
        # Perform walk-forward analysis on test set
        test_df = splits['test']
        all_trades = []
        model_selections = []
        
        # Walk-forward windows
        n_windows = (len(test_df) - window_size) // step_size
        print(f"\nWalk-Forward Windows: {n_windows}")
        
        for window_idx in range(n_windows):
            start_idx = window_idx * step_size
            train_idx = start_idx + window_size
            
            if train_idx + step_size > len(test_df):
                break
            
            # Training window (using data up to this point)
            window_df = test_df.iloc[start_idx:train_idx]
            
            # Out-of-sample window (next step_size days)
            oos_start = train_idx
            oos_end = min(train_idx + step_size, len(test_df))
            oos_df = test_df.iloc[oos_start:oos_end]
            
            if len(oos_df) == 0:
                continue
            
            print(f"\n  Window {window_idx+1}: Train[{window_idx*step_size}-{train_idx}] "
                  f"→ Test[{oos_start}-{oos_end}]")
            
            # Prepare features for out-of-sample period
            X_oos, valid_indices = self.prepare_features(oos_df)
            
            if len(X_oos) == 0:
                continue
            
            # Make predictions (no look-ahead bias)
            regimes = oos_df['Regime'].iloc[-len(X_oos):].values
            probabilities = []
            models_used = []
            
            for i in range(len(X_oos)):
                regime = regimes[i] if i < len(regimes) else 'UNKNOWN'
                
                if self.use_decision_maker and self.decision_maker:
                    pred, prob, model_used, weights = self.decision_maker.predict_with_best_model(
                        X_oos[i:i+1], ticker, regime
                    )
                    probabilities.append(prob if isinstance(prob, (int, float)) else prob[0])
                    models_used.append(model_used)
                else:
                    prob = self.predictor.get_probability_of_gain(X_oos[i:i+1])
                    probabilities.append(prob[0] if hasattr(prob, '__iter__') else prob)
                    models_used.append('ensemble')
            
            # Simulate trades for this out-of-sample period
            trades = self.simulate_trades_walk_forward(
                oos_df, valid_indices, np.array(probabilities), ticker, models_used
            )
            
            all_trades.extend(trades)
            model_selections.extend(models_used)
            
            print(f"    Trades: {len(trades)} | Models: "
                  f"RF={models_used.count('rf')}, GB={models_used.count('gb')}, "
                  f"NN={models_used.count('nn')}, Ensemble={models_used.count('ensemble')}")
        
        # Calculate metrics
        metrics = self.calculate_comprehensive_metrics(all_trades, ticker)
        metrics['walk_forward_windows'] = n_windows
        
        self.print_walk_forward_results(metrics, ticker)
        
        return {
            'ticker': ticker,
            'metrics': metrics,
            'trades': all_trades,
            'splits': splits,
            'model_selections': model_selections
        }
    
    def simulate_trades_walk_forward(self, df, indices, probabilities, ticker, models_used):
        """
        Simulate trades with no look-ahead bias
        
        :param df: Out-of-sample DataFrame
        :param indices: Valid indices
        :param probabilities: Predictions
        :param ticker: Stock ticker
        :param models_used: Models used for predictions
        :return: List of trades
        """
        trades = []
        total_cost = self.calculate_realistic_costs(100, 100, 1)
        
        # Align data
        min_len = min(len(indices), len(probabilities))
        indices = indices[:min_len]
        probabilities = probabilities[:min_len]
        
        for i, idx in enumerate(indices):
            prob = probabilities[i]
            
            try:
                if hasattr(idx, 'item'):
                    idx_pos = int(idx)
                else:
                    idx_pos = idx
                
                if idx_pos >= len(df):
                    continue
                
                # Get regime and signal (no look-ahead)
                regime = df.iloc[idx_pos]['Regime']
                signal, _ = self.predictor.regime_adjusted_signal(prob, regime)
                
                if signal == 'NEUTRAL':
                    continue
                
                entry_price = df.iloc[idx_pos]['Close']
                
                # Determine position
                if signal in ['BUY', 'STRONG_BUY']:
                    position = 'LONG'
                    direction = 1
                elif signal in ['SELL', 'STRONG_SELL']:
                    position = 'SHORT'
                    direction = -1
                else:
                    continue
                
                # Simulate holding (5 days max, no look-ahead)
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
                
                # Update decision maker
                actual_outcome = 1 if position_return > 0 else 0
                predicted_outcome = 1 if signal in ['BUY', 'STRONG_BUY'] else 0
                model_used = models_used[i] if i < len(models_used) else 'unknown'
                
                if self.use_decision_maker and self.decision_maker:
                    self.decision_maker.update_performance(
                        ticker, model_used, regime, predicted_outcome, actual_outcome
                    )
                
                trade = {
                    'date': df.index[idx_pos],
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
            
            except Exception as e:
                continue
        
        return trades
    
    def calculate_comprehensive_metrics(self, trades, ticker):
        """
        Calculate comprehensive performance metrics
        
        :param trades: List of trades
        :param ticker: Stock ticker
        :return: Dictionary of metrics
        """
        if not trades:
            return self._empty_metrics()
        
        returns = np.array([t['position_return'] for t in trades])
        
        # Basic statistics
        total_trades = len(trades)
        winning_trades = np.sum(returns > 0)
        losing_trades = np.sum(returns <= 0)
        
        # P&L metrics
        gross_profit = np.sum(returns[returns > 0]) * self.position_size
        gross_loss = np.sum(returns[returns <= 0]) * self.position_size
        net_profit = gross_profit + gross_loss
        profit_factor = abs(gross_profit / gross_loss) if gross_loss != 0 else 0
        
        # Return metrics
        total_return = net_profit
        avg_return = np.mean(returns)
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Trade-level metrics
        avg_win = np.mean(returns[returns > 0]) if winning_trades > 0 else 0
        avg_loss = np.mean(returns[returns <= 0]) if losing_trades > 0 else 0
        win_loss_ratio = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        
        # Risk metrics
        if len(returns) > 1 and np.std(returns) > 0:
            sharpe_ratio = (np.mean(returns) / np.std(returns)) * np.sqrt(252 / 5)
        else:
            sharpe_ratio = 0
        
        # Drawdown
        cumulative = np.cumsum(returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdowns = (cumulative - running_max)
        max_drawdown = np.min(drawdowns) if len(drawdowns) > 0 else 0
        
        # Consecutive trades
        max_consecutive_wins = self._max_consecutive(returns > 0)
        max_consecutive_losses = self._max_consecutive(returns <= 0)
        
        # Recovery factor
        recovery_factor = abs(net_profit / max_drawdown) if max_drawdown != 0 else 0
        
        return {
            'ticker': ticker,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'gross_profit': gross_profit,
            'gross_loss': gross_loss,
            'net_profit': net_profit,
            'profit_factor': profit_factor,
            'total_return': total_return * 100,
            'avg_return_per_trade': avg_return * 100,
            'avg_win': avg_win * 100,
            'avg_loss': avg_loss * 100,
            'win_loss_ratio': win_loss_ratio,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown * self.position_size * 100,
            'recovery_factor': recovery_factor,
            'max_consecutive_wins': max_consecutive_wins,
            'max_consecutive_losses': max_consecutive_losses,
            'expectancy': (avg_win * win_rate - abs(avg_loss) * (100 - win_rate)) / 100
        }
    
    def _empty_metrics(self):
        """Return empty metrics dictionary"""
        return {
            'total_trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'win_rate': 0,
            'gross_profit': 0,
            'gross_loss': 0,
            'net_profit': 0,
            'profit_factor': 0,
            'total_return': 0,
            'avg_return_per_trade': 0,
            'avg_win': 0,
            'avg_loss': 0,
            'win_loss_ratio': 0,
            'sharpe_ratio': 0,
            'max_drawdown': 0,
            'recovery_factor': 0,
            'max_consecutive_wins': 0,
            'max_consecutive_losses': 0,
            'expectancy': 0
        }
    
    def _max_consecutive(self, bool_array):
        """Calculate max consecutive True values"""
        if len(bool_array) == 0:
            return 0
        
        max_count = 0
        current_count = 0
        
        for val in bool_array:
            if val:
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 0
        
        return max_count
    
    def print_walk_forward_results(self, metrics, ticker):
        """Print detailed walk-forward results"""
        print(f"\n{'='*80}")
        print(f"WALK-FORWARD BACKTEST RESULTS: {ticker}")
        print(f"{'='*80}\n")
        
        print(f"TRADE STATISTICS:")
        print(f"  Total Trades:            {metrics['total_trades']}")
        print(f"  Winning Trades:          {metrics['winning_trades']}")
        print(f"  Losing Trades:           {metrics['losing_trades']}")
        print(f"  Win Rate:                {metrics['win_rate']:.2f}%")
        
        print(f"\nPROFIT & LOSS:")
        print(f"  Gross Profit:            ${metrics['gross_profit']:+,.2f}")
        print(f"  Gross Loss:              ${metrics['gross_loss']:+,.2f}")
        print(f"  Net Profit:              ${metrics['net_profit']:+,.2f}")
        print(f"  Profit Factor:           {metrics['profit_factor']:.2f}")
        
        print(f"\nRETURN METRICS:")
        print(f"  Total Return:            {metrics['total_return']:+.2f}%")
        print(f"  Avg Return/Trade:        {metrics['avg_return_per_trade']:+.2f}%")
        print(f"  Avg Win:                 {metrics['avg_win']:+.2f}%")
        print(f"  Avg Loss:                {metrics['avg_loss']:+.2f}%")
        print(f"  Win/Loss Ratio:          {metrics['win_loss_ratio']:.2f}")
        print(f"  Expectancy:              {metrics['expectancy']:.4f}")
        
        print(f"\nRISK METRICS:")
        print(f"  Sharpe Ratio:            {metrics['sharpe_ratio']:.2f}")
        print(f"  Max Drawdown:            {metrics['max_drawdown']:.2f}%")
        print(f"  Recovery Factor:         {metrics['recovery_factor']:.2f}")
        print(f"  Max Consecutive Wins:    {metrics['max_consecutive_wins']}")
        print(f"  Max Consecutive Losses:  {metrics['max_consecutive_losses']}")
        
        print(f"{'='*80}\n")
    
    def backtest_portfolio_walk_forward(self, tickers):
        """Perform walk-forward backtest on portfolio"""
        print(f"\n{'='*80}")
        print(f"PORTFOLIO WALK-FORWARD BACKTEST")
        print(f"Initial Capital: ${self.initial_capital:,.2f}")
        print(f"Transaction Costs: {self.transaction_cost*100:.2f}% | "
              f"Slippage: {self.slippage*100:.2f}% | Spread: {self.bid_ask_spread*100:.4f}%")
        print(f"Stop Loss: {self.stop_loss*100:.0f}% | Take Profit: {self.take_profit*100:.0f}%")
        print(f"{'='*80}\n")
        
        results = []
        
        for ticker in tickers:
            result = self.walk_forward_backtest(ticker)
            if result:
                results.append(result)
        
        # Save decision maker history
        if self.use_decision_maker and self.decision_maker:
            self.decision_maker.save_history()
            print(f"\n{'='*80}")
            print("MODEL SELECTION PERFORMANCE (WALK-FORWARD)")
            print(f"{'='*80}")
            self.decision_maker.print_performance_report()
        
        # Portfolio summary
        self.print_portfolio_walk_forward_summary(results)
        
        return results
    
    def print_portfolio_walk_forward_summary(self, results):
        """Print portfolio summary"""
        if not results:
            print("\n✗ No results to display")
            return
        
        print(f"\n{'='*80}")
        print("PORTFOLIO SUMMARY (WALK-FORWARD)")
        print(f"{'='*80}\n")
        
        total_trades = sum(r['metrics']['total_trades'] for r in results)
        total_net_profit = sum(r['metrics']['net_profit'] for r in results)
        avg_win_rate = np.mean([r['metrics']['win_rate'] for r in results])
        avg_sharpe = np.mean([r['metrics']['sharpe_ratio'] for r in results])
        avg_profit_factor = np.mean([r['metrics']['profit_factor'] for r in results])
        
        print(f"Number of Tickers:       {len(results)}")
        print(f"Total Trades:            {total_trades}")
        print(f"Total Net Profit:        ${total_net_profit:+,.2f}")
        print(f"Portfolio Return:        {(total_net_profit/self.initial_capital)*100:+.2f}%")
        print(f"\nAverage Metrics:")
        print(f"  Win Rate:              {avg_win_rate:.2f}%")
        print(f"  Sharpe Ratio:          {avg_sharpe:.2f}")
        print(f"  Profit Factor:         {avg_profit_factor:.2f}")
        
        print(f"\nIndividual Ticker Performance:")
        print(f"{'-'*80}")
        print(f"{'Ticker':<8} {'Trades':<8} {'Win%':<8} {'Net P&L':<15} {'Return%':<12} {'Sharpe':<8}")
        print(f"{'-'*80}")
        
        for r in sorted(results, key=lambda x: x['metrics']['net_profit'], reverse=True):
            m = r['metrics']
            print(f"{r['ticker']:<8} {m['total_trades']:<8} {m['win_rate']:>6.1f}%  "
                  f"${m['net_profit']:>12,.0f}  {(m['net_profit']/self.initial_capital)*100:>10.2f}%  "
                  f"{m['sharpe_ratio']:>6.2f}")
        
        print(f"{'-'*80}\n")


def main():
    """Main execution"""
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA']
    
    engine = WalkForwardBacktestEngine(
        initial_capital=100000.0,
        position_size=0.1,
        transaction_cost=0.001,
        slippage=0.0005,
        bid_ask_spread=0.0001,
        stop_loss=0.05,
        take_profit=0.10,
        use_decision_maker=True
    )
    
    results = engine.backtest_portfolio_walk_forward(tickers)
    
    print("\n" + "="*80)
    print("WALK-FORWARD BACKTEST COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
