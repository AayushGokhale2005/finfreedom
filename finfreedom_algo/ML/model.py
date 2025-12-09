"""
Machine Learning Model Training Pipeline - Scikit-Learn Version
Uses Random Forest and Gradient Boosting for price prediction
Target: Predict if price at t+5 days > price at t by X%
"""

import numpy as np
import pandas as pd
import os
import sys
import warnings
import joblib
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    accuracy_score, 
    roc_auc_score, 
    precision_score, 
    recall_score, 
    f1_score
)
import matplotlib.pyplot as plt

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from data_cleaning import load_and_clean_dataset, REQUIRED_NUMERIC_COLS

warnings.filterwarnings('ignore')

FEATURE_COLS = [
    'RSI', 'MACD', 'Signal', 'MACD_Hist',
    'SMA_20', 'SMA_50', 'SMA_200',
    'BB_upper', 'BB_middle', 'BB_lower',
    'Volume', 'Price_Change'
]

from get_stock_data import SP500_TICKERS
class DataPreprocessor:
    """Prepare and normalize data for ML models"""
    
    def __init__(self, lookback_period=60, forecast_period=5, price_threshold=1.0):
        """
        :param lookback_period: Number of days to look back (60 days = 3 months)
        :param forecast_period: Number of days ahead to predict (5 days = 1 week)
        :param price_threshold: Price change threshold in percentage for classification (default: 1.0% - more realistic)
        """
        self.lookback_period = lookback_period
        self.forecast_period = forecast_period
        self.price_threshold = price_threshold
        self.scaler = StandardScaler()
        
    def load_ticker_data(self, ticker: str, data_path: str = 'training_data'):
        """Load and clean ticker data"""
        try:
            df = load_and_clean_dataset(ticker, data_path=data_path)
            return df
        except Exception as e:
            print(f"✗ Error loading {ticker}: {str(e)}")
            return None
    
    def create_lag_features(self, data: np.ndarray, n_lags: int = 5):
        """
        Create lag features for time-series data
        
        :param data: Input features array
        :param n_lags: Number of lags to create
        :return: Features with lag columns
        """
        df_lags = pd.DataFrame(data)
        for lag in range(1, n_lags + 1):
            for col in df_lags.columns:
                df_lags[f'{col}_lag_{lag}'] = df_lags[col].shift(lag)
        
        return df_lags.dropna().values
    
    def prepare_features(self, df: pd.DataFrame, use_lags: bool = True, n_lags: int = 3):
        """
        Prepare features for model training
        
        :param df: Input dataframe with stock data
        :param use_lags: Whether to create lag features
        :param n_lags: Number of lags to use (reduced to 3 for simplicity)
        :return: X (features), y (labels), feature_names
        """
        # Feature columns
        feature_cols = FEATURE_COLS
        
        available_features = [f for f in feature_cols if f in df.columns]
        X = df[available_features].values
        
        # Normalize features
        X_normalized = self.scaler.fit_transform(X)
        
        # Create labels based on future price movement
        close_prices = df['Close'].values
        labels = []
        
        for i in range(len(close_prices) - self.forecast_period):
            current_price = close_prices[i]
            future_price = close_prices[i + self.forecast_period]
            price_change = ((future_price - current_price) / current_price) * 100
            label = 1 if price_change >= self.price_threshold else 0
            labels.append(label)
        
        # Remove last forecast_period rows to match labels
        X_normalized = X_normalized[:-self.forecast_period]
        y = np.array(labels)
        
        # Create lag features if requested
        if use_lags:
            X_with_lags = self.create_lag_features(X_normalized, n_lags)
            # Align labels to lagged feature length
            if len(y) > len(X_with_lags):
                y = y[-len(X_with_lags):]
            elif len(X_with_lags) > len(y):
                X_with_lags = X_with_lags[-len(y):]

            # Build feature names with lags
            feature_names = []
            for lag in range(0, n_lags + 1):
                suffix = '' if lag == 0 else f'_lag_{lag}'
                feature_names.extend([f"{f}{suffix}" for f in available_features])

            return X_with_lags, y, feature_names
        else:
            return X_normalized, y, available_features


class RandomForestModel:
    """Random Forest Classifier for stock price prediction"""
    
    def __init__(self, n_estimators=300, max_depth=30, min_samples_split=2, min_samples_leaf=1):
        """
        :param n_estimators: Number of trees
        :param max_depth: Maximum depth of trees
        :param min_samples_split: Minimum samples to split
        :param min_samples_leaf: Minimum samples at leaf node
        """
        self.model = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            min_samples_leaf=min_samples_leaf,
            class_weight='balanced',  # FIX CLASS IMBALANCE
            random_state=42,
            n_jobs=-1,
            verbose=0
        )
        
    def train(self, X_train, y_train):
        """Train Random Forest model"""
        print("\n" + "="*60)
        print("Training Random Forest Model")
        print("="*60)
        print(f"Training samples: {len(X_train)}")
        print(f"Feature count: {X_train.shape[1]}")
        
        self.model.fit(X_train, y_train)
        print("✓ Model trained successfully")
        
    def evaluate(self, X_test, y_test):
        """Evaluate Random Forest model"""
        y_pred = self.model.predict(X_test)
        y_pred_prob = self.model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_pred_prob)
        
        print("\n" + "="*60)
        print("Random Forest Model Evaluation")
        print("="*60)
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")
        print(f"ROC-AUC:   {roc_auc:.4f}")
        print(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")
        print(f"\nConfusion Matrix:\n{confusion_matrix(y_test, y_pred)}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'y_pred': y_pred,
            'y_pred_prob': y_pred_prob
        }
    
    def get_feature_importance(self, feature_names: list, top_n: int = 10):
        """Get and display feature importance"""
        importances = self.model.feature_importances_
        n = min(len(feature_names), len(importances))
        importance_df = pd.DataFrame({
            'feature': feature_names[:n],
            'importance': importances[:n]
        }).sort_values('importance', ascending=False)
        
        print(f"\nTop {top_n} Important Features:")
        print(importance_df.head(top_n).to_string(index=False))
        
        return importance_df
    
    def save(self, filepath: str):
        """Save trained model"""
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        joblib.dump(self.model, filepath)
        print(f"✓ Random Forest model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load trained model"""
        self.model = joblib.load(filepath)
        print(f"✓ Random Forest model loaded from {filepath}")


class GradientBoostModel:
    """Gradient Boosting Classifier for stock price prediction"""
    
    def __init__(self, n_estimators=300, learning_rate=0.05, max_depth=8, min_samples_split=2):
        """
        :param n_estimators: Number of boosting stages
        :param learning_rate: Learning rate shrinkage
        :param max_depth: Maximum depth of trees
        :param min_samples_split: Minimum samples to split
        """
        self.model = GradientBoostingClassifier(
            n_estimators=n_estimators,
            learning_rate=learning_rate,
            max_depth=max_depth,
            min_samples_split=min_samples_split,
            random_state=42,
            verbose=0
        )
        self.use_class_weight = True
        
    def train(self, X_train, y_train):
        """Train Gradient Boosting model with class weighting"""
        print("\n" + "="*60)
        print("Training Gradient Boosting Model")
        print("="*60)
        print(f"Training samples: {len(X_train)}")
        print(f"Feature count: {X_train.shape[1]}")
        
        # Apply sample weighting for class imbalance
        if self.use_class_weight:
            from sklearn.utils.class_weight import compute_sample_weight
            sample_weights = compute_sample_weight('balanced', y_train)
            self.model.fit(X_train, y_train, sample_weight=sample_weights)
        else:
            self.model.fit(X_train, y_train)
        
        print("✓ Model trained successfully")
        
    def evaluate(self, X_test, y_test):
        """Evaluate Gradient Boosting model"""
        y_pred = self.model.predict(X_test)
        y_pred_prob = self.model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_pred_prob)
        
        print("\n" + "="*60)
        print("Gradient Boosting Model Evaluation")
        print("="*60)
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")
        print(f"ROC-AUC:   {roc_auc:.4f}")
        print(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")
        print(f"\nConfusion Matrix:\n{confusion_matrix(y_test, y_pred)}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'y_pred': y_pred,
            'y_pred_prob': y_pred_prob
        }
    
    def get_feature_importance(self, feature_names: list, top_n: int = 10):
        """Get and display feature importance"""
        importances = self.model.feature_importances_
        n = min(len(feature_names), len(importances))
        importance_df = pd.DataFrame({
            'feature': feature_names[:n],
            'importance': importances[:n]
        }).sort_values('importance', ascending=False)
        
        print(f"\nTop {top_n} Important Features:")
        print(importance_df.head(top_n).to_string(index=False))
        
        return importance_df
    
    def save(self, filepath: str):
        """Save trained model"""
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        joblib.dump(self.model, filepath)
        print(f"✓ Gradient Boosting model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load trained model"""
        self.model = joblib.load(filepath)
        print(f"✓ Gradient Boosting model loaded from {filepath}")


class NeuralNetworkModel:
    """Multi-Layer Perceptron (Neural Network) for sentiment prediction"""
    
    def __init__(self, hidden_layers=(100, 50, 25), learning_rate=0.001, max_iter=500):
        """
        :param hidden_layers: Tuple defining hidden layer sizes (default: 3 layers)
        :param learning_rate: Learning rate for Adam optimizer
        :param max_iter: Maximum number of training iterations
        """
        self.model = MLPClassifier(
            hidden_layer_sizes=hidden_layers,
            activation='relu',
            solver='adam',
            learning_rate_init=learning_rate,
            max_iter=max_iter,
            alpha=0.0001,  # L2 regularization
            batch_size='auto',
            early_stopping=True,
            validation_fraction=0.1,
            random_state=42,
            verbose=False
        )
        
    def train(self, X_train, y_train):
        """Train Neural Network model"""
        print("\n" + "="*60)
        print("Training Neural Network Model (MLP)")
        print("="*60)
        print(f"Training samples: {len(X_train)}")
        print(f"Feature count: {X_train.shape[1]}")
        print(f"Architecture: {self.model.hidden_layer_sizes}")
        
        self.model.fit(X_train, y_train)
        print(f"✓ Model trained successfully in {self.model.n_iter_} iterations")
        
    def evaluate(self, X_test, y_test):
        """Evaluate Neural Network model"""
        y_pred = self.model.predict(X_test)
        y_pred_prob = self.model.predict_proba(X_test)[:, 1]
        
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, zero_division=0)
        recall = recall_score(y_test, y_pred, zero_division=0)
        f1 = f1_score(y_test, y_pred, zero_division=0)
        roc_auc = roc_auc_score(y_test, y_pred_prob)
        
        print("\n" + "="*60)
        print("Neural Network Model Evaluation")
        print("="*60)
        print(f"Accuracy:  {accuracy:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"F1-Score:  {f1:.4f}")
        print(f"ROC-AUC:   {roc_auc:.4f}")
        print(f"\nClassification Report:\n{classification_report(y_test, y_pred)}")
        print(f"\nConfusion Matrix:\n{confusion_matrix(y_test, y_pred)}")
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'roc_auc': roc_auc,
            'y_pred': y_pred,
            'y_pred_prob': y_pred_prob
        }
    
    def get_sentiment_probabilities(self, X):
        """
        Get probability-based sentiment predictions
        Returns probabilities for both classes [negative, positive]
        """
        return self.model.predict_proba(X)
    
    def save(self, filepath: str):
        """Save trained model"""
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        joblib.dump(self.model, filepath)
        print(f"✓ Neural Network model saved to {filepath}")
    
    def load(self, filepath: str):
        """Load trained model"""
        self.model = joblib.load(filepath)
        print(f"✓ Neural Network model loaded from {filepath}")




class MLPipeline:
    """Complete ML training pipeline using Scikit-Learn"""
    
    def __init__(self, lookback_period=60, forecast_period=5, price_threshold=1.0):
        self.preprocessor = DataPreprocessor(lookback_period, forecast_period, price_threshold)
        self.rf_model = None
        self.gb_model = None
        self.nn_model = None
        self.rf_results = None
        self.gb_results = None
        self.nn_results = None
        
    def train_on_ticker(self, tickers, test_size=0.2, val_size=0.1):
        """
        Train both models on one or more tickers
        
        :param tickers: Single ticker (str) or list of tickers
        :type tickers: str or list
        :param test_size: Test set size (default 0.2)
        :param val_size: Validation set size (default 0.1)
        :return: True if at least one ticker trained successfully
        """
        # Convert single ticker to list
        if isinstance(tickers, str):
            tickers = [tickers]
        
        success_count = 0
        all_X_train, all_y_train = [], []
        all_X_test, all_y_test = [], []
        feature_names = None
        
        # Load and combine data from all tickers
        print(f"\n{'='*60}")
        print(f"Training models on {len(tickers)} ticker(s)")
        print(f"{'='*60}")
        
        for ticker in tickers:
            # Load data
            df = self.preprocessor.load_ticker_data(ticker)
            if df is None:
                print(f"⚠ Skipping {ticker}: Unable to load data")
                continue
            
            print(f"\n✓ Loaded {len(df)} records for {ticker}")
            
            # Skip if insufficient data
            if len(df) < 100:
                print(f"⚠ Skipping {ticker}: Insufficient data (need at least 100 records, got {len(df)})")
                continue
            
            # Prepare features
            X, y, current_features = self.preprocessor.prepare_features(df, use_lags=True, n_lags=3)
            
            # Validate features and labels
            if X is None or len(X) == 0 or len(y) == 0:
                print(f"⚠ Skipping {ticker}: No valid features after preprocessing")
                continue
            
            feature_names = current_features  # Store feature names from last ticker
            
            # Train/test split
            n_samples = len(X)
            train_idx = int(n_samples * (1 - test_size))
            
            X_train = X[:train_idx]
            y_train = y[:train_idx]
            X_test = X[train_idx:]
            y_test = y[train_idx:]
            
            # Accumulate data
            all_X_train.append(X_train)
            all_y_train.append(y_train)
            all_X_test.append(X_test)
            all_y_test.append(y_test)
            
            print(f"  Features: {X.shape[1]}, Labels: BUY={np.sum(y)}, SELL={len(y)-np.sum(y)}")
            print(f"  Train samples: {len(X_train)}, Test samples: {len(X_test)}")
            
            success_count += 1
        
        if success_count == 0:
            print("✗ No tickers loaded successfully")
            return False
        
        # Combine all data
        print(f"\n[1/3] Combining data from {success_count} ticker(s)...")
        X_train_combined = np.vstack(all_X_train)
        y_train_combined = np.hstack(all_y_train)
        X_test_combined = np.vstack(all_X_test)
        y_test_combined = np.hstack(all_y_test)
        
        print(f"  Combined train shape: {X_train_combined.shape}")
        print(f"  Combined test shape: {X_test_combined.shape}")
        print(f"  Label distribution (train): BUY={np.sum(y_train_combined)}, SELL={len(y_train_combined)-np.sum(y_train_combined)}")

        # Align lengths in case of any off-by-one differences after concatenation
        test_len = min(len(X_test_combined), len(y_test_combined))
        X_test_combined = X_test_combined[:test_len]
        y_test_combined = y_test_combined[:test_len]
        
        # Train Random Forest
        print("\n[2/3] Training Random Forest...")
        self.rf_model = RandomForestModel(n_estimators=300, max_depth=30)
        self.rf_model.train(X_train_combined, y_train_combined)
        self.rf_results = self.rf_model.evaluate(X_test_combined, y_test_combined)
        if feature_names:
            self.rf_model.get_feature_importance(feature_names, top_n=10)
        
        # Train Gradient Boosting
        print("\n[3/3] Training Gradient Boosting...")
        self.gb_model = GradientBoostModel(n_estimators=300, learning_rate=0.05)
        self.gb_model.train(X_train_combined, y_train_combined)
        self.gb_results = self.gb_model.evaluate(X_test_combined, y_test_combined)
        if feature_names:
            self.gb_model.get_feature_importance(feature_names, top_n=10)
        
        # Train Neural Network for Sentiment
        print("\n[4/4] Training Neural Network (for sentiment analysis)...")
        self.nn_model = NeuralNetworkModel(hidden_layers=(100, 50, 25), learning_rate=0.001, max_iter=500)
        self.nn_model.train(X_train_combined, y_train_combined)
        self.nn_results = self.nn_model.evaluate(X_test_combined, y_test_combined)
        
        return True
    
    def save_models(self, model_dir: str = 'ML'):
        """Save trained models"""
        os.makedirs(model_dir, exist_ok=True)
        
        if self.rf_model:
            self.rf_model.save(os.path.join(model_dir, 'random_forest_model.pkl'))
        
        if self.gb_model:
            self.gb_model.save(os.path.join(model_dir, 'gradient_boost_model.pkl'))
        
        if self.nn_model:
            self.nn_model.save(os.path.join(model_dir, 'neural_network_model.pkl'))
        
        print(f"✓ Models saved to {model_dir}/")


if __name__ == "__main__":
    # Initialize pipeline with improved parameters
    pipeline = MLPipeline(lookback_period=60, forecast_period=5, price_threshold=1.0)  # Changed to 1% threshold
    
    # Get all available tickers from training_data folder
    import glob
    training_files = glob.glob('training_data/*_historical_data.csv')
    available_tickers = [os.path.basename(f).replace('_historical_data.csv', '') for f in training_files]
    
    print(f"\nFound {len(available_tickers)} tickers in training_data/")
    print(f"Training on: {', '.join(available_tickers)}\n")
    
    # Train on all available tickers for better generalization
    success = pipeline.train_on_ticker(available_tickers)
    
    if success:
        # Save models
        pipeline.save_models()
        
        print("\n" + "="*60)
        print("Training Complete!")
        print("="*60)
