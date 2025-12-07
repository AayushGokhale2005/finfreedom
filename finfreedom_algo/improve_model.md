# Model Accuracy Improvement Guide

## Current Problems Identified:
1. **Only SHORT predictions** - Model never predicts UP (0 LONG trades out of 2,500+)
2. **Low accuracy** (~40%) - Barely better than random guessing  
3. **Consistent losses** - All 10 stocks losing money (-1.5% to -20% returns)
4. **Severe class imbalance** - Model heavily biased toward predicting DOWN (class 0)

## ✅ IMPROVEMENTS IMPLEMENTED:

### 1. **Fixed Class Imbalance** (CRITICAL FIX)
```python
# Random Forest
class_weight='balanced'  # Automatically adjusts for imbalanced classes

# Gradient Boosting  
sample_weights = compute_sample_weight('balanced', y_train)
model.fit(X_train, y_train, sample_weight=sample_weights)
```
**Impact:** Forces model to pay equal attention to UP and DOWN predictions

### 2. **Optimized Model Hyperparameters**
```python
# Random Forest (was: 100 trees, depth 15)
n_estimators=300        # More trees = better learning
max_depth=30           # Deeper trees = capture complexity
min_samples_split=2    # Allow finer splits
min_samples_leaf=1     # More precise leaf nodes

# Gradient Boosting (was: 100 trees, lr 0.1, depth 5)
n_estimators=300       # More boosting stages
learning_rate=0.05     # Slower, more careful learning
max_depth=8            # Deeper trees
min_samples_split=2    # Finer granularity
```
**Impact:** Better model capacity to learn patterns

### 3. **More Realistic Target**
```python
# Changed from 2.0% to 1.0%
price_threshold=1.0  # Predict if price goes up >=1% in 5 days
```
**Impact:** 2% in 5 days is aggressive (~100% annualized). 1% is more achievable.

### 4. **Reduced Feature Complexity**
```python
# Changed from 5 lags to 3 lags
n_lags=3  # Was: 5
```
**Impact:** Reduces features from 72 to 48, prevents overfitting

### 5. **Train on All Available Data**
```python
# Now training on ALL 26 tickers instead of just 5
available_tickers = glob.glob('training_data/*_historical_data.csv')
```
**Impact:** Better generalization across different stocks

## 🚀 TO RETRAIN THE MODEL:

```bash
python retrain_model.py
```

This will:
- Load all 26 tickers from training_data/
- Train both models with improved settings
- Save new models to ML/ folder
- Show training metrics

## 📊 TO TEST IMPROVEMENTS:

```bash
python backtesting.py
```

Compare with old results in `backtest_results.csv`

## 🎯 EXPECTED IMPROVEMENTS:

### Before (Current Results):
- ❌ Accuracy: ~40%
- ❌ Long trades: 0 (never predicts UP!)
- ❌ Portfolio return: -10%
- ❌ Win rate: ~38%

### After (Target Results):
- ✅ Accuracy: 50-55% (better than random)
- ✅ Long trades: >0 (balanced predictions)
- ✅ Portfolio return: 0-5% (profitable or break-even)
- ✅ Win rate: 45-50% (with proper risk management)

## 🔧 ADDITIONAL IMPROVEMENTS TO TRY (If Still Poor):

### 1. Add More Technical Indicators
Edit `stock_feature_calculation.py` to add:
- **Momentum**: ROC (Rate of Change)
- **Volatility**: ATR (Average True Range)
- **Volume**: OBV (On-Balance Volume)
- **Trend**: ADX (Average Directional Index)

### 2. Use Advanced Ensemble Models
Install and try:
```bash
pip install xgboost lightgbm
```

Replace in model.py:
```python
from xgboost import XGBClassifier
model = XGBClassifier(scale_pos_weight=ratio, n_estimators=300)
```

### 3. Optimize Prediction Threshold
Instead of 0.5, find optimal threshold:
```python
from sklearn.metrics import precision_recall_curve
precision, recall, thresholds = precision_recall_curve(y_test, y_proba)
# Find threshold that maximizes F1 score
```

### 4. Use Time Series Cross-Validation
```python
from sklearn.model_selection import TimeSeriesSplit
tscv = TimeSeriesSplit(n_splits=5)
for train_idx, test_idx in tscv.split(X):
    # Train and validate
```

### 5. Feature Engineering
Add derived features:
```python
df['RSI_trend'] = df['RSI'].diff()
df['Price_momentum'] = df['Close'].pct_change(periods=10)
df['Volume_ratio'] = df['Volume'] / df['Volume'].rolling(20).mean()
```

## 📈 MONITORING MODEL PERFORMANCE:

Look for these in training output:
- **Class distribution**: Should see ~50/50 or at least 40/60 split
- **Precision & Recall**: Both should be >0.45
- **ROC-AUC**: Should be >0.55 (0.5 is random guessing)
- **Confusion Matrix**: Should predict both classes, not just one

## ⚠️ RED FLAGS:

- All predictions are 0 or all are 1 → Class imbalance not fixed
- Accuracy >90% on training → Overfitting
- Win rate <40% → Model not learning patterns
- Sharpe ratio <0 → Losing money even with good accuracy
