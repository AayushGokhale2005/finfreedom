"""
Advanced Probabilistic Trading System
- Probability-based predictions (not binary labels)
- Regime detection (Bull/Bear/Sideways)
- Walk-forward backtesting
- Transaction costs & slippage included
- Multi-regime strategies
"""

import numpy as np
import pandas as pd
import os
import sys
import joblib
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler

# Add project root to path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from data_cleaning import load_and_clean_dataset


def compute_RSI(df, period=14):
    """Calculate RSI indicator"""
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def compute_ATR(df, period=14):
    """Calculate Average True Range for volatility"""
    df['H-L'] = df['High'] - df['Low']
    df['H-PC'] = abs(df['High'] - df['Close'].shift())
    df['L-PC'] = abs(df['Low'] - df['Close'].shift())
    df['TR'] = df[['H-L', 'H-PC', 'L-PC']].max(axis=1)
    atr = df['TR'].rolling(period).mean()
    return atr


def detect_market_regime(df, sma_short=50, sma_long=200):
    """
    Detect market regime: Bull, Bear, or Sideways
    
    Bull: SMA50 > SMA200 and price > SMA50
    Bear: SMA50 < SMA200 and price < SMA50
    Sideways: Low ATR (less than 1% of price)
    
    :param df: DataFrame with OHLCV data
    :param sma_short: Short-term SMA period
    :param sma_long: Long-term SMA period
    :return: Regime label for each row
    """
    df = df.copy()
    
    # Calculate SMAs if not already present
    if 'SMA_50' not in df.columns:
        df['SMA_short'] = df['Close'].rolling(sma_short).mean()
    else:
        df['SMA_short'] = df['SMA_50']
    
    if 'SMA_200' not in df.columns:
        df['SMA_long'] = df['Close'].rolling(sma_long).mean()
    else:
        df['SMA_long'] = df['SMA_200']
    
    # Calculate ATR
    df['ATR'] = compute_ATR(df, 14)
    atr_threshold = df['Close'] * 0.01  # 1% of price
    
    # Determine regime
    regimes = []
    for i in range(len(df)):
        # Use forward fill for missing SMA values if we have enough history
        sma_short = df['SMA_short'].iloc[i]
        sma_long = df['SMA_long'].iloc[i]
        
        if pd.isna(sma_short):
            sma_short = df['SMA_short'].iloc[:i+1].dropna().iloc[-1] if len(df['SMA_short'].iloc[:i+1].dropna()) > 0 else None
        if pd.isna(sma_long):
            sma_long = df['SMA_long'].iloc[:i+1].dropna().iloc[-1] if len(df['SMA_long'].iloc[:i+1].dropna()) > 0 else None
        
        if sma_short is None or sma_long is None:
            regimes.append('TRANSITION')
        elif pd.notna(df['ATR'].iloc[i]) and df['ATR'].iloc[i] < atr_threshold.iloc[i]:
            regimes.append('SIDEWAYS')
        elif sma_short > sma_long and df['Close'].iloc[i] > sma_short:
            regimes.append('BULL')
        elif sma_short < sma_long and df['Close'].iloc[i] < sma_short:
            regimes.append('BEAR')
        else:
            regimes.append('TRANSITION')
    
    return pd.Series(regimes, index=df.index)


class ProbabilisticPredictor:
    """
    Predict probability of price increase rather than binary labels
    Supports probability-based trading rules and regime-specific strategies
    """
    
    def __init__(self, model_dir=None):
        if model_dir is None:
            # Use absolute path based on this script's location
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_dir = os.path.join(script_dir, 'ML')
        self.model_dir = model_dir
        self.rf_model = None
        self.gb_model = None
        self.scaler = StandardScaler()
        self.load_models()
    
    def load_models(self):
        """Load trained ML models"""
        rf_path = os.path.join(self.model_dir, 'random_forest_model.pkl')
        gb_path = os.path.join(self.model_dir, 'gradient_boost_model.pkl')
        
        try:
            if os.path.exists(rf_path):
                self.rf_model = joblib.load(rf_path)
                print(f"+ Loaded Random Forest model")
            else:
                print(f"! Random Forest model not found")
        except Exception as e:
            print(f"X Error loading Random Forest: {e}")
        
        try:
            if os.path.exists(gb_path):
                self.gb_model = joblib.load(gb_path)
                print(f"+ Loaded Gradient Boosting model")
            else:
                print(f"! Gradient Boosting model not found")
        except Exception as e:
            print(f"X Error loading Gradient Boosting: {e}")
    
    def get_probability_of_gain(self, X):
        """
        Get probability of gain from ensemble models
        Returns average of RF and GB probabilities
        
        :param X: Feature matrix
        :return: Probability array (0 to 1)
        """
        if self.rf_model is None or self.gb_model is None:
            return None
        
        # Get probabilities from both models
        rf_prob = self.rf_model.predict_proba(X)[:, 1]
        gb_prob = self.gb_model.predict_proba(X)[:, 1]
        
        # Ensemble: average probabilities
        ensemble_prob = (rf_prob + gb_prob) / 2
        
        return ensemble_prob
    
    def trading_signal(self, probability):
        """
        Generate trading signal based on probability thresholds
        
        Rules:
        - P > 0.70: STRONG_BUY
        - 0.60-0.70: BUY
        - 0.52-0.60: HOLD (weak buy signal)
        - 0.48-0.52: NEUTRAL (no action)
        - 0.40-0.48: HOLD (weak sell signal)
        - 0.30-0.40: SELL
        - < 0.30: STRONG_SELL
        
        :param probability: Probability of gain (0-1)
        :return: Signal and confidence level
        """
        if probability > 0.70:
            return 'STRONG_BUY', probability
        elif probability > 0.60:
            return 'BUY', probability
        elif probability > 0.52:
            return 'HOLD', probability
        elif probability > 0.48:
            return 'NEUTRAL', probability
        elif probability > 0.40:
            return 'HOLD', probability
        elif probability > 0.30:
            return 'SELL', probability
        else:
            return 'STRONG_SELL', probability
    
    def regime_adjusted_signal(self, probability, regime):
        """
        Adjust trading signal based on market regime
        
        In Bull: More aggressive buying, avoid shorts
        In Bear: More conservative selling, avoid aggressive longs
        In Sideways: Only high-confidence trades
        In Transition: Use base signal with caution
        
        :param probability: Probability of gain
        :param regime: Market regime (BULL, BEAR, SIDEWAYS, TRANSITION)
        :return: Adjusted signal
        """
        base_signal, conf = self.trading_signal(probability)
        
        if regime == 'BULL':
            # More aggressive in bull markets
            if probability > 0.55:
                return 'BUY', conf
            elif probability > 0.48:
                return 'HOLD', conf
            elif probability < 0.30:
                return 'HOLD', conf  # Avoid aggressive shorts in bull
            else:
                return base_signal, conf
                
        elif regime == 'BEAR':
            # More conservative in bear markets
            if probability < 0.45:
                return 'SELL', conf
            elif probability < 0.52:
                return 'HOLD', conf
            elif probability > 0.70:
                return 'HOLD', conf  # Avoid aggressive longs in bear
            else:
                return base_signal, conf
                
        elif regime == 'SIDEWAYS':
            # Only trade high conviction in sideways
            if probability > 0.65 or probability < 0.35:
                return base_signal, conf
            else:
                return 'NEUTRAL', conf
        
        else:  # TRANSITION or UNKNOWN
            # Conservative in transitions
            if probability > 0.70 or probability < 0.30:
                return base_signal, conf * 0.8
            else:
                return 'NEUTRAL', conf
    
    def prepare_features(self, df, n_lags=3):
        """Prepare features with lagged values"""
        feature_cols = [
            'RSI', 'MACD', 'Signal', 'MACD_Hist',
            'SMA_20', 'SMA_50', 'SMA_200',
            'BB_upper', 'BB_middle', 'BB_lower',
            'Volume', 'Price_Change'
        ]
        
        # Get features
        X = df[feature_cols].values
        X_normalized = self.scaler.fit_transform(X)
        
        # Create lag features
        df_lags = pd.DataFrame(X_normalized)
        for lag in range(1, n_lags + 1):
            for col in df_lags.columns:
                df_lags[f'{col}_lag_{lag}'] = df_lags[col].shift(lag)
        
        df_lags = df_lags.dropna()
        return df_lags.values, df.index[n_lags:]


class WalkForwardBacktester:
    """
    Walk-forward backtesting for realistic market simulation
    - Train on 2 years, test on 3 months
    - Slide window forward
    - Include transaction costs
    """
    
    def __init__(self, 
                 ticker,
                 train_period_days=504,  # ~2 years
                 test_period_days=63,    # ~3 months
                 transaction_cost=0.001,
                 slippage=0.0005):
        """
        :param ticker: Stock ticker
        :param train_period_days: Training window size (~2 years)
        :param test_period_days: Testing window size (~3 months)
        :param transaction_cost: Commission per trade (0.1%)
        :param slippage: Bid-ask spread and price impact (0.05%)
        """
        self.ticker = ticker
        self.train_period = train_period_days
        self.test_period = test_period_days
        self.transaction_cost = transaction_cost
        self.slippage = slippage
        self.predictor = ProbabilisticPredictor()
    
    def backtest(self, data_dir='training_data'):
        """
        Run walk-forward backtest on ticker
        
        :param data_dir: Directory with historical data
        :return: Backtest results
        """
        print(f"\n{'='*70}")
        print(f"Walk-Forward Backtest: {self.ticker}")
        print(f"{'='*70}")
        print(f"Train period: {self.train_period} days")
        print(f"Test period: {self.test_period} days")
        print(f"Transaction cost: {self.transaction_cost*100:.2f}%")
        print(f"Slippage: {self.slippage*100:.2f}%")
        
        # Load data
        try:
            df = load_and_clean_dataset(self.ticker, data_dir)
        except Exception as e:
            print(f"X Error loading {self.ticker}: {e}")
            return None
        
        print(f"+ Loaded {len(df)} historical records")
        
        # Detect regime for all data
        df['Regime'] = detect_market_regime(df)
        
        # Run walk-forward windows
        all_trades = []
        total_pnl = 0
        window_results = []
        
        for start_idx in range(0, len(df) - self.train_period - self.test_period, self.test_period):
            window_end = start_idx + self.train_period + self.test_period
            
            if window_end > len(df):
                break
            
            train_df = df.iloc[start_idx:start_idx + self.train_period]
            test_df = df.iloc[start_idx + self.train_period:window_end]
            
            # Generate predictions for test period
            X_test, indices = self.predictor.prepare_features(test_df)
            probabilities = self.predictor.get_probability_of_gain(X_test)
            
            # Generate signals
            window_trades = []
            for i, (idx, prob) in enumerate(zip(indices, probabilities)):
                regime = test_df.iloc[i]['Regime']
                signal, conf = self.predictor.regime_adjusted_signal(prob, regime)
                
                if signal in ['BUY', 'STRONG_BUY']:
                    entry_price = test_df.iloc[i]['Close']
                    # Assume 5-day holding period
                    if i + 5 < len(test_df):
                        exit_price = test_df.iloc[i + 5]['Close']
                        ret = (exit_price - entry_price) / entry_price
                        cost = self.transaction_cost + self.slippage
                        pnl = (ret - cost) * 100  # as percentage
                        
                        window_trades.append({
                            'date': test_df.index[i],
                            'signal': signal,
                            'probability': prob,
                            'regime': regime,
                            'entry_price': entry_price,
                            'exit_price': exit_price,
                            'return': ret * 100,
                            'pnl': pnl
                        })
                        
                        total_pnl += pnl
            
            if window_trades:
                window_results.append({
                    'window': len(window_results),
                    'period': f"{train_df.index[0]} to {test_df.index[-1]}",
                    'trades': len(window_trades),
                    'avg_pnl': np.mean([t['pnl'] for t in window_trades]),
                    'win_rate': len([t for t in window_trades if t['pnl'] > 0]) / len(window_trades) * 100
                })
                
                all_trades.extend(window_trades)
        
        # Summarize results
        results = {
            'ticker': self.ticker,
            'total_trades': len(all_trades),
            'total_pnl': total_pnl,
            'avg_pnl': np.mean([t['pnl'] for t in all_trades]) if all_trades else 0,
            'win_rate': len([t for t in all_trades if t['pnl'] > 0]) / len(all_trades) * 100 if all_trades else 0,
            'window_results': window_results,
            'trades': all_trades
        }
        
        self.print_results(results)
        return results
    
    def print_results(self, results):
        """Print backtest results"""
        print(f"\n{'-'*70}")
        print("WALK-FORWARD BACKTEST RESULTS")
        print(f"{'-'*70}")
        print(f"Total Trades: {results['total_trades']}")
        print(f"Total P&L: {results['total_pnl']:+.2f}%")
        print(f"Avg P&L per Trade: {results['avg_pnl']:+.2f}%")
        print(f"Win Rate: {results['win_rate']:.2f}%")
        
        if results['window_results']:
            print(f"\nWindow-by-Window Results:")
            for wr in results['window_results']:
                print(f"  Window {wr['window']}: {wr['trades']} trades, "
                      f"Avg PnL {wr['avg_pnl']:+.2f}%, Win {wr['win_rate']:.1f}%")
        print(f"{'-'*70}\n")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("ADVANCED PROBABILISTIC TRADING SYSTEM")
    print("="*70)
    
    # Test on a few tickers with walk-forward backtesting
    test_tickers = ['AAPL', 'MSFT', 'GOOGL']
    
    all_results = []
    for ticker in test_tickers:
        backtester = WalkForwardBacktester(ticker)
        results = backtester.backtest()
        if results:
            all_results.append(results)
    
    # Portfolio summary
    if all_results:
        print("\n" + "="*70)
        print("PORTFOLIO SUMMARY")
        print("="*70)
        total_trades = sum(r['total_trades'] for r in all_results)
        avg_pnl = np.mean([r['avg_pnl'] for r in all_results])
        avg_win_rate = np.mean([r['win_rate'] for r in all_results])
        
        print(f"Total Trades (all): {total_trades}")
        print(f"Average P&L per Trade: {avg_pnl:+.2f}%")
        print(f"Average Win Rate: {avg_win_rate:.2f}%")
        print("="*70)
