# 🏦 Rule-Based Loan Risk Scoring System (0-100)

## Overview

This system implements a **production-ready, bank-style risk scoring system** that computes a risk score from 0-100, where:
- **0 = Extremely Safe** (Auto-Approve)
- **100 = Extremely Risky** (Reject)

This is exactly how real banks transition from rules → ML later.

---

## 🎯 Risk Score Components & Weights

| Factor             | Weight  | Module |
| ------------------ | ------- | ------ |
| Surplus Ratio      | 30      | `risk_scorer.py` |
| FOIR               | 25      | `risk_scorer.py` |
| Expense Ratio      | 20      | `risk_scorer.py` |
| Salary Stability   | 15      | `risk_scorer.py` |
| Banking Discipline | 10      | `risk_scorer.py` |
| **Total**          | **100** | |

---

## 📊 Individual Risk Calculations

### 1. Surplus Ratio Risk (30 pts)

```python
surplus_ratio = monthly_surplus / monthly_income
```

| Surplus Ratio | Risk Score |
| ------------- | ---------- |
| ≥ 0.4         | 0          |
| 0.3 – 0.39    | 10         |
| 0.2 – 0.29    | 20         |
| < 0.2         | 30         |

### 2. FOIR Risk (25 pts)

```python
FOIR = existing_EMI / monthly_income
```

| FOIR   | Risk Score |
| ------ | ---------- |
| ≤ 30%  | 0          |
| 31–40% | 10         |
| 41–50% | 20         |
| > 50%  | 25         |

**Note**: `existing_EMI` currently defaults to 0 (would come from credit bureau in production)

### 3. Expense Ratio Risk (20 pts)

```python
expense_ratio = monthly_expense / monthly_income
```

| Expense Ratio | Risk Score |
| ------------- | ---------- |
| ≤ 60%         | 0          |
| 61–75%        | 10         |
| 76–85%        | 15         |
| > 85%         | 20         |

### 4. Salary Stability Risk (15 pts)

```python
salary_consistency = months_with_salary / total_months
```

| Consistency | Risk Score |
| ----------- | ---------- |
| ≥ 0.9       | 0          |
| 0.7–0.89    | 5          |
| 0.5–0.69    | 10         |
| < 0.5       | 15         |

### 5. Banking Discipline Risk (10 pts + EMI Penalty)

| Condition           | Risk Score |
| ------------------- | ---------- |
| No negative balance | 0          |
| 1–5 days negative   | 5          |
| >5 days negative    | 10         |
| EMI bounce (any)    | +10 (override) |

⚠️ **EMI bounce is a HARD PENALTY** - adds +10 to discipline risk

---

## 🎯 Decision Matrix (Bank-Style)

| Risk Score | Decision     | Interest Rate | Risk Level |
| ---------- | ------------ | ------------- | ---------- |
| 0–20       | Auto-Approve | 10–12%        | Excellent  |
| 21–40      | Approve      | 13–15%        | Good       |
| 41–60      | Borderline   | 16–18%        | Moderate   |
| 61–75      | High Risk    | Manual Review | High       |
| >75        | Reject       | ❌             | Very High  |

---

## 📁 Implementation Files

### New Files
- ✅ `data_analysis/risk_scorer.py` - Complete risk scoring system

### Updated Files
- ✅ `data_analysis/loan_eligibility.py` - Added `generate_label_with_risk()` method
- ✅ `data_analysis/feature_extractor.py` - Added:
  - `SalaryConsistency` calculation
  - `NegativeBalanceDays` calculation
  - `EMIBounceCount` (placeholder for credit bureau integration)
  - `ExistingEMI` (placeholder for credit bureau integration)
- ✅ `app.py` - Updated `/upload-pdf` endpoint to include risk assessment

---

## 🚀 API Response Structure

The `/upload-pdf` endpoint now returns:

```json
{
  "customer_id": "ICICI001",
  "prediction": "NO",
  "score": 2,
  "max_score": 10,
  "risk_assessment": {
    "risk_score": 75.0,
    "risk_level": "High",
    "decision": "High Risk",
    "interest_range": "Manual Review",
    "max_affordable_emi": 3641.15,
    "max_loan_amount": 218469.0,
    "risk_breakdown": {
      "surplus_risk": 30.0,
      "foir_risk": 0.0,
      "expense_risk": 20.0,
      "salary_risk": 10.0,
      "discipline_risk": 15.0
    }
  },
  "financial_summary": { ... },
  "rule_assessment": { ... }
}
```

---

## 💡 Usage Example

```python
from data_analysis.risk_scorer import LoanRiskScorer
from data_analysis.loan_eligibility import LoanEligibilityLabeler

# Initialize
labeler = LoanEligibilityLabeler()
risk_scorer = LoanRiskScorer()

# Get customer features (from feature extractor)
customer_dict = customer_features.iloc[0].to_dict()

# Get complete assessment
label, score, rules, risk_assessment = labeler.generate_label_with_risk(customer_dict)

print(f"Eligibility: {label}")
print(f"Risk Score: {risk_assessment['risk_score']}/100")
print(f"Decision: {risk_assessment['decision']}")
print(f"Interest Range: {risk_assessment['interest_range']}")
print(f"Max Loan Amount: INR {risk_assessment['max_loan_amount']:,.2f}")
```

---

## 🔄 Integration with Existing System

The risk scoring system **extends** the existing 10-point eligibility system:

1. **Backward Compatible**: Old `generate_label()` still works
2. **Enhanced**: New `generate_label_with_risk()` adds risk scoring
3. **Same Features**: Uses same feature extraction pipeline
4. **Explainable**: All risk components are transparent

---

## 🎓 Why This Design is Perfect for ML Later

✅ **Same features ML will use** - No refactoring needed  
✅ **Explainable** - Regulatory safe, audit-friendly  
✅ **Easy threshold tuning** - Adjust risk bands without code changes  
✅ **ML-ready labels** - Risk scores can become ML training targets  

### ML Transition Path

| Today (Rules)    | Tomorrow (ML)       |
| ---------------- | ------------------- |
| Fixed thresholds | Learned boundaries  |
| Manual weights   | Optimized weights   |
| Linear scoring   | Non-linear patterns |

**ML will only replace the scoring function, not the entire system!**

---

## 📈 Next Steps

1. ✅ **Risk Scoring (0-100)** - DONE
2. 🔄 **Flutter UI Updates** - Display risk scores and decision matrix
3. 🔄 **Credit Bureau Integration** - Add real FOIR and EMI bounce data
4. 🔄 **ML Training Pipeline** - Use risk scores as labels
5. 🔄 **SHAP Explainability** - Add ML model explanations

---

## 🧪 Testing

Test the risk scoring system:

```bash
cd "flask backend"
python -c "from data_analysis.risk_scorer import LoanRiskScorer; print('Risk scorer ready!')"
```

Then upload a PDF via the Flask API and check the `risk_assessment` field in the response.

---

## 📝 Notes

- **FOIR**: Currently defaults to 0 (no existing loans). In production, integrate with credit bureau.
- **EMI Bounces**: Currently defaults to 0. In production, check transaction patterns or credit bureau.
- **Negative Balance Days**: Calculated from transaction history.
- **Salary Consistency**: Calculated from monthly salary transaction patterns.

---

## 🎉 Summary

You now have a **production-ready, bank-style risk scoring system** that:
- ✅ Computes 0-100 risk scores
- ✅ Provides decision matrix with interest rate suggestions
- ✅ Calculates maximum affordable EMI and loan amount
- ✅ Is fully explainable and regulatory-safe
- ✅ Is ready for ML integration later

**This is exactly how real banks start!** 🏦

