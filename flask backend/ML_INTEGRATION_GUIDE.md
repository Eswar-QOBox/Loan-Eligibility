# 🤖 ML Integration Guide

This guide explains how to integrate Machine Learning models into the loan eligibility prediction system.

---

## 📋 Overview

The ML integration allows you to:
- **Train ML models** on rule-based labels
- **Switch between rules and ML** predictions
- **Compare performance** of different approaches
- **Maintain explainability** with feature importance

---

## 🚀 Quick Start

### Step 1: Generate Labeled Training Data

```bash
cd "flask backend"
python data_analysis/process_loan_data.py
```

This creates `results/labeled_customers.csv` with features and rule-based labels.

### Step 2: Train ML Models

```bash
python train_ml_models.py
```

This will:
- Load labeled data
- Train 4 models (Logistic Regression, Random Forest, Gradient Boosting, XGBoost)
- Select best model based on F1 score
- Save models to `models/` directory

### Step 3: Use ML Predictions

**Option A: Via API**
```bash
# Add ?use_ml=true to request
curl -X POST http://localhost:5000/upload-pdf \
  -F "file=@statement.pdf" \
  -F "use_ml=true"
```

**Option B: Via Flutter UI**
- Toggle "Use ML Prediction" switch in the app

---

## 📊 ML Models Trained

| Model | Type | Use Case |
|-------|------|----------|
| **Logistic Regression** | Linear | Baseline, interpretable |
| **Random Forest** | Ensemble | Robust, feature importance |
| **Gradient Boosting** | Ensemble | High accuracy |
| **XGBoost** | Ensemble | Best performance (if available) |

**Best Model Selection**: Automatically selects model with highest F1 score.

---

## 🎯 Features Used for ML

The ML models use the same features as rule-based system:

1. **AvgMonthlyIncome** - Average monthly income
2. **AvgMonthlyExpense** - Average monthly expense
3. **AvgMonthlySavings** - Average monthly savings
4. **AvgExpenseRatio** - Expense to income ratio
5. **AvgBalance** - Average account balance
6. **IncomeStability** - Income coefficient of variation
7. **SalaryConsistency** - Months with salary / total months
8. **MonthsObserved** - Number of months in statement
9. **TotalTransactions** - Total transaction count
10. **IncomeStd, ExpenseStd** - Income/expense variability
11. **MinIncome, MaxIncome** - Income range
12. **NegativeBalanceDays** - Banking discipline metric
13. **Age** - Customer age (if available)
14. **Gender_M** - Gender encoding (if available)

---

## 📈 Model Evaluation

Models are evaluated on:
- **Accuracy** - Overall correctness
- **Precision** - True positives / (True positives + False positives)
- **Recall** - True positives / (True positives + False negatives)
- **F1 Score** - Harmonic mean of precision and recall
- **ROC AUC** - Area under ROC curve

**Best Model**: Selected based on **F1 Score** (balances precision and recall).

---

## 🔄 Switching Between Rules and ML

### Backend (Flask API)

```python
# Rule-based (default)
POST /upload-pdf
  -F "file=@statement.pdf"

# ML-based
POST /upload-pdf
  -F "file=@statement.pdf"
  -F "use_ml=true"
```

### Frontend (Flutter)

Add a toggle switch in the UI to select prediction method.

---

## 📁 File Structure

```
flask backend/
├── data_analysis/
│   ├── ml_trainer.py          # ML training module
│   ├── ml_predictor.py        # ML prediction module
│   ├── feature_extractor.py   # Feature extraction
│   └── loan_eligibility.py    # Rule-based labeling
├── models/                    # Trained models (created after training)
│   ├── best_model.pkl        # Best trained model
│   ├── scaler.pkl            # Feature scaler
│   ├── feature_names.txt      # Feature list
│   └── model_metadata.json   # Model info
├── results/
│   └── labeled_customers.csv  # Training data
└── train_ml_models.py         # Training script
```

---

## 🎓 Training Process

1. **Load Labeled Data**: Uses rule-based labels as ground truth
2. **Prepare Features**: Selects and cleans features
3. **Split Data**: 80% training, 20% testing
4. **Train Models**: Trains all 4 models
5. **Evaluate**: Calculates metrics for each model
6. **Select Best**: Chooses model with highest F1 score
7. **Save Models**: Saves best model and scaler

---

## 🔍 Feature Importance

ML models provide feature importance showing which features matter most:

```python
feature_importance = {
    'AvgExpenseRatio': 0.25,
    'AvgMonthlySavings': 0.20,
    'IncomeStability': 0.15,
    ...
}
```

This helps understand what drives predictions.

---

## 🚨 Important Notes

1. **Training Data**: ML models learn from rule-based labels
2. **Same Features**: Uses same features as rule-based system
3. **Backward Compatible**: Rules still work if ML unavailable
4. **Explainable**: Feature importance available
5. **Production Ready**: Models can be deployed alongside rules

---

## 📝 Next Steps

1. ✅ **Train Models** - Run `train_ml_models.py`
2. ✅ **Test ML Predictions** - Use `use_ml=true` in API
3. 🔄 **Add Frontend Toggle** - Switch between rules/ML
4. 🔄 **Add SHAP Explainability** - Detailed feature explanations
5. 🔄 **A/B Testing** - Compare rules vs ML performance

---

## 🎉 Benefits of ML Integration

✅ **Better Accuracy** - ML can learn non-linear patterns  
✅ **Adaptive** - Improves with more data  
✅ **Feature Discovery** - Finds hidden patterns  
✅ **Scalable** - Handles large datasets efficiently  
✅ **Maintainable** - Same feature pipeline as rules  

**The system now supports both rule-based and ML-based predictions!** 🚀

