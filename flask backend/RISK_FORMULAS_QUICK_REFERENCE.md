# 🧮 Risk Scoring Formulas - Quick Reference

## 📐 Core Formulas

### 1. Surplus Ratio Risk (0-30 points)

```python
surplus_ratio = (monthly_income - monthly_expense) / monthly_income

if surplus_ratio >= 0.4:    risk = 0
elif surplus_ratio >= 0.3:  risk = 10
elif surplus_ratio >= 0.2:  risk = 20
else:                       risk = 30
```

**Example:**
- Income: ₹200,000, Expense: ₹150,000
- Surplus: ₹50,000
- Ratio: 50,000 / 200,000 = 0.25 (25%)
- **Risk: 20 points**

---

### 2. FOIR Risk (0-25 points)

```python
foir = existing_EMI / monthly_income

if foir <= 0.30:    risk = 0
elif foir <= 0.40:  risk = 10
elif foir <= 0.50:  risk = 20
else:               risk = 25
```

**Example:**
- Income: ₹200,000, Existing EMI: ₹70,000
- FOIR: 70,000 / 200,000 = 0.35 (35%)
- **Risk: 10 points**

---

### 3. Expense Ratio Risk (0-20 points)

```python
expense_ratio = monthly_expense / monthly_income

if expense_ratio <= 0.60:    risk = 0
elif expense_ratio <= 0.75:  risk = 10
elif expense_ratio <= 0.85:  risk = 15
else:                        risk = 20
```

**Example:**
- Income: ₹200,000, Expense: ₹170,000
- Ratio: 170,000 / 200,000 = 0.85 (85%)
- **Risk: 15 points**

---

### 4. Salary Stability Risk (0-15 points)

```python
salary_consistency = months_with_salary / total_months

if salary_consistency >= 0.9:    risk = 0
elif salary_consistency >= 0.7:  risk = 5
elif salary_consistency >= 0.5: risk = 10
else:                            risk = 15
```

**Example:**
- Total Months: 12, Months with Salary: 10
- Consistency: 10 / 12 = 0.833 (83.3%)
- **Risk: 5 points**

---

### 5. Banking Discipline Risk (0-10 points + penalty)

```python
# Negative Balance Risk
if negative_balance_days == 0:     risk = 0
elif negative_balance_days <= 5:  risk = 5
else:                              risk = 10

# EMI Bounce Penalty (adds +10)
if emi_bounce_count > 0:
    risk += 10

# Final discipline risk (capped at 20)
discipline_risk = min(risk, 20)
```

**Example:**
- Negative Balance Days: 3
- EMI Bounce: 0
- **Risk: 5 points**

**Example with EMI Bounce:**
- Negative Balance Days: 0
- EMI Bounce: 1
- **Risk: 10 points** (hard penalty)

---

## 🎯 Total Risk Score

```python
total_risk = (
    surplus_risk +      # 0-30
    foir_risk +         # 0-25
    expense_risk +      # 0-20
    salary_risk +        # 0-15
    discipline_risk     # 0-20 (with EMI penalty)
)

# Cap at 100
total_risk = min(total_risk, 100)
```

---

## 💰 Loan Affordability

### Maximum Affordable EMI

```python
max_affordable_emi = monthly_surplus × 0.5

# Safety margin: Only 50% of surplus used for EMI
# Remaining 50% reserved for emergencies
```

**Example:**
- Monthly Surplus: ₹50,000
- **Max Affordable EMI: ₹25,000**

---

### Maximum Loan Amount

```python
max_loan_amount = min(
    max_affordable_emi × tenure_months,  # EMI-based
    monthly_income × 15                   # Income-based cap
)

# tenure_months = 60 (default)
# Income multiplier = 15x (bank standard)
```

**Example:**
- Max Affordable EMI: ₹25,000
- Tenure: 60 months
- Monthly Income: ₹200,000

- EMI-based: ₹25,000 × 60 = ₹1,500,000
- Income-based: ₹200,000 × 15 = ₹3,000,000

- **Max Loan Amount: ₹1,500,000** (minimum of both)

---

## 📊 Decision Matrix

```python
if risk_score <= 20:
    decision = "Auto-Approve"
    interest_range = "10-12%"
elif risk_score <= 40:
    decision = "Approve"
    interest_range = "13-15%"
elif risk_score <= 60:
    decision = "Borderline"
    interest_range = "16-18%"
elif risk_score <= 75:
    decision = "High Risk"
    interest_range = "Manual Review"
else:
    decision = "Reject"
    interest_range = "N/A"
```

---

## 🔢 Complete Example

### Input Data
```
Monthly Income:     ₹197,460.51
Monthly Expense:   ₹190,172.22
Monthly Surplus:   ₹7,288.29
Total Months:      12
Salary Months:     10
Negative Days:     0
Existing EMI:      ₹0
EMI Bounces:       0
```

### Calculations

1. **Surplus Ratio**
   - Ratio: 7,288.29 / 197,460.51 = 0.037 (3.7%)
   - **Risk: 30 points** (since < 0.2)

2. **FOIR**
   - FOIR: 0 / 197,460.51 = 0 (0%)
   - **Risk: 0 points** (since ≤ 30%)

3. **Expense Ratio**
   - Ratio: 190,172.22 / 197,460.51 = 0.963 (96.3%)
   - **Risk: 20 points** (since > 85%)

4. **Salary Stability**
   - Consistency: 10 / 12 = 0.833 (83.3%)
   - **Risk: 5 points** (since 0.7-0.89)

5. **Banking Discipline**
   - Negative Days: 0 → Risk: 0
   - EMI Bounces: 0 → Penalty: 0
   - **Risk: 0 points**

### Total Risk Score
```
Total = 30 + 0 + 20 + 5 + 0 = 55 points
```

### Decision
```
Risk Score: 55/100
Decision: Borderline
Interest Range: 16-18%
Risk Level: Moderate
```

### Loan Affordability
```
Max Affordable EMI = 7,288.29 × 0.5 = ₹3,644.15

Max Loan Amount = min(
    3,644.15 × 60 = ₹218,649,
    197,460.51 × 15 = ₹2,961,907.65
) = ₹218,649
```

---

## 📝 Key Thresholds Summary

| Metric | Excellent | Good | Moderate | Poor |
|--------|-----------|------|----------|------|
| **Surplus Ratio** | ≥40% (0 pts) | 30-39% (10 pts) | 20-29% (20 pts) | <20% (30 pts) |
| **FOIR** | ≤30% (0 pts) | 31-40% (10 pts) | 41-50% (20 pts) | >50% (25 pts) |
| **Expense Ratio** | ≤60% (0 pts) | 61-75% (10 pts) | 76-85% (15 pts) | >85% (20 pts) |
| **Salary Consistency** | ≥90% (0 pts) | 70-89% (5 pts) | 50-69% (10 pts) | <50% (15 pts) |
| **Negative Balance** | 0 days (0 pts) | 1-5 days (5 pts) | >5 days (10 pts) | - |
| **EMI Bounce** | 0 (0 pts) | Any (10 pts penalty) | - | - |

---

## 🎓 Interpretation Guide

### Low Risk (0-20 points)
- ✅ Excellent financial health
- ✅ Auto-approved with best rates
- ✅ Low default probability

### Moderate Risk (21-60 points)
- ⚠️ Some concerns but manageable
- ⚠️ Approved with higher interest
- ⚠️ Requires monitoring

### High Risk (61-100 points)
- ❌ Significant financial stress
- ❌ Manual review or rejection
- ❌ High default probability

---

## 🔍 Red Flags

1. **Surplus Ratio < 20%**: Spending too much
2. **FOIR > 50%**: Over-leveraged
3. **Expense Ratio > 85%**: Living paycheck to paycheck
4. **EMI Bounce**: Serious red flag - immediate concern
5. **Salary Consistency < 50%**: Unreliable income

---

This quick reference matches the actual implementation in `risk_scorer.py`!

