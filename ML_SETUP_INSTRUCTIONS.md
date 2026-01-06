# 🤖 ML Integration Setup Instructions

## Quick Start Guide

### Step 1: Generate Training Data

First, you need labeled data to train the ML models. The system uses rule-based labels as training data.

```bash
cd "flask backend"
python data_analysis/process_loan_data.py
```

This creates `results/labeled_customers.csv` with features and rule-based labels.

**Note**: If you don't have `bank_transactions.csv`, you can:
1. Upload PDFs via the Flutter app (they'll be processed)
2. Or use existing transaction data

### Step 2: Train ML Models

```bash
python train_ml_models.py
```

This will:
- ✅ Load labeled data
- ✅ Train 4 ML models:
  - Logistic Regression
  - Random Forest
  - Gradient Boosting
  - XGBoost (if available)
- ✅ Select best model (highest F1 score)
- ✅ Save models to `models/` directory

**Expected Output:**
```
Training logistic_regression...
  Accuracy: 0.8500
  F1 Score: 0.8200
  ROC AUC: 0.9100

Training random_forest...
  Accuracy: 0.8800
  F1 Score: 0.8600
  ROC AUC: 0.9300

...

Best Model: random_forest
F1 Score: 0.8600
Accuracy: 0.8800

Models saved to models/
```

### Step 3: Test ML Predictions

**Option A: Via Flutter UI**
1. Open the Flutter app
2. Toggle "ML Prediction" switch ON
3. Upload a PDF
4. See ML-based prediction

**Option B: Via API**
```bash
curl -X POST http://localhost:5000/upload-pdf \
  -F "file=@statement.pdf" \
  -F "use_ml=true"
```

---

## 📁 File Structure After Training

```
flask backend/
├── models/                    # Created after training
│   ├── best_model.pkl        # Best trained model
│   ├── scaler.pkl            # Feature scaler
│   ├── feature_names.txt     # List of features
│   └── model_metadata.json   # Model info & metrics
├── results/
│   └── labeled_customers.csv  # Training data
└── data_analysis/
    ├── ml_trainer.py          # Training module
    └── ml_predictor.py        # Prediction module
```

---

## 🔄 Switching Between Rules and ML

### In Flutter UI:
- **Toggle OFF** = Rule-based prediction (default)
- **Toggle ON** = ML-based prediction

### In API:
- `use_ml=false` or omit = Rule-based
- `use_ml=true` = ML-based

---

## 🎯 What Gets Trained?

The ML models learn from:
- **Features**: Same features as rule-based system
  - AvgMonthlyIncome, AvgMonthlyExpense, AvgMonthlySavings
  - AvgExpenseRatio, AvgBalance, IncomeStability
  - SalaryConsistency, MonthsObserved, etc.
- **Labels**: Rule-based YES/NO labels (as ground truth)

---

## 📊 Model Performance

After training, check `models/model_metadata.json` for:
- Model accuracy
- F1 score
- ROC AUC
- Feature importance

---

## 🚨 Troubleshooting

### Error: "ML models not available"
**Solution**: Train models first using `train_ml_models.py`

### Error: "No labeled data found"
**Solution**: Run `process_loan_data.py` first to generate labels

### Error: "XGBoost not available"
**Solution**: Install XGBoost (optional):
```bash
pip install xgboost
```

### Models not loading
**Solution**: Check that `models/` directory exists and contains:
- `best_model.pkl`
- `scaler.pkl`
- `feature_names.txt`
- `model_metadata.json`

---

## ✅ Verification

1. **Check models exist:**
   ```bash
   ls models/
   ```

2. **Test ML prediction:**
   - Toggle ML switch ON in Flutter
   - Upload PDF
   - Should see "ML Prediction" in response

3. **Check API response:**
   - Response should include `"prediction_method": "ml"`
   - May include `"ml_prediction"` section with feature importance

---

## 🎉 Success!

Once models are trained:
- ✅ ML predictions work via API
- ✅ Flutter UI toggle works
- ✅ Feature importance available
- ✅ Can compare rules vs ML

**The system now supports both rule-based and ML-based predictions!** 🚀

