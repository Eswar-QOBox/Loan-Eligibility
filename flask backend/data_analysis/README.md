# Loan Eligibility Feature Extraction & Labeling System

This module implements a **rule-based loan eligibility labeling system** that generates YES/NO labels from bank transaction data using salary vs spend logic.

## 📁 Module Structure

```
data_analysis/
├── __init__.py                 # Module initialization
├── feature_extractor.py        # Feature extraction from transactions
├── loan_eligibility.py         # Rule-based labeling logic
├── process_loan_data.py        # Main processing script
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd "flask backend"
pip install -r requirements.txt
```

### 2. Run Feature Extraction & Labeling

```bash
python data_analysis/process_loan_data.py
```

This will:
- Load bank transactions CSV
- Extract monthly financial aggregates
- Generate loan eligibility labels (YES/NO)
- Save labeled dataset to `labeled_customers.csv`

## 📊 Features Extracted

### Monthly Aggregates (per customer-month):
- `MonthlyIncome`: Average monthly income (salary + credits)
- `MonthlyExpense`: Average monthly expenses (debits)
- `MonthlySavings`: Income - Expense
- `ExpenseRatio`: Expense / Income
- `AvgBalance`: Average account balance
- `TransactionCount`: Number of transactions

### Customer-Level Features:
- `AvgMonthlyIncome`: Average income across all months
- `AvgMonthlyExpense`: Average expenses
- `AvgMonthlySavings`: Average savings
- `AvgExpenseRatio`: Average expense ratio
- `AvgBalance`: Average bank balance
- `IncomeStability`: Coefficient of variation (lower = more stable)
- `MonthsObserved`: Number of months of data
- `TotalTransactions`: Total transaction count

## 🎯 Loan Eligibility Rules

### Scoring System (10 points total):

| Rule | Points | Criteria |
|------|--------|----------|
| **Income Sufficient** | +2 | Monthly income ≥ ₹20,000 |
| **Expense Ratio** | +3 | Expense ratio ≤ 0.65 (65%) |
| **Savings Adequate** | +2 | Savings ≥ 20% of income |
| **Balance Sufficient** | +2 | Balance ≥ 2× monthly expense |
| **Income Stable** | +1 | Low income variation (CV ≤ 0.30) |

### Eligibility Decision:
- **Score ≥ 7** → **YES** (Eligible)
- **Score < 7** → **NO** (Not Eligible)

## 🔧 Configuration

You can customize the rules in `process_loan_data.py`:

```python
df_labeled = process_and_label(
    input_file=INPUT_FILE,
    output_file=OUTPUT_FILE,
    min_salary=20000,              # Minimum income threshold
    expense_ratio_threshold=0.65    # Max acceptable expense ratio
)
```

Or modify the `LoanEligibilityLabeler` directly:

```python
labeler = LoanEligibilityLabeler(
    min_salary=20000,
    expense_ratio_threshold=0.65,
    savings_ratio_threshold=0.20,
    balance_multiplier=2.0,
    income_stability_threshold=0.30,
    passing_score=7
)
```

## 📝 Usage Examples

### Extract Features Only

```python
from data_analysis.feature_extractor import FeatureExtractor

extractor = FeatureExtractor(min_salary_threshold=20000)
customer_features = extractor.extract_features(df_transactions)
```

### Generate Labels

```python
from data_analysis.loan_eligibility import LoanEligibilityLabeler

labeler = LoanEligibilityLabeler()
df_labeled = labeler.label_customers(customer_features_df)
```

### Get Explanation for Single Customer

```python
customer_dict = customer_features_df.iloc[0].to_dict()
explanation = labeler.get_explanation(customer_dict)
print(explanation)
```

## 📈 Output

The labeled dataset includes:
- All extracted features
- `LoanEligibility`: YES/NO label
- `EligibilityScore`: Score out of 10
- Individual rule results (boolean columns)

## 🎓 Next Steps

1. **Train ML Model**: Use the labeled dataset to train a predictive model
2. **Compare Performance**: Rule-based vs ML-based accuracy
3. **LLM Integration**: Use labels + features to generate human-readable explanations
4. **Feature Engineering**: Add more sophisticated features (trends, seasonality, etc.)

## 🔍 Algorithm Details

### Salary Detection
- Identifies largest credit transaction per customer-month
- Marks transactions ≥ 90% of max credit as salary
- Falls back to total credits if no clear salary pattern

### Transaction Classification
- Uses account balance changes to infer credit vs debit
- Large amounts (>₹5000) more likely credits
- Small frequent transactions more likely expenses

### Income Stability
- Calculates coefficient of variation (std/mean)
- Lower CV = more stable income
- Threshold: CV ≤ 0.30 considered stable

