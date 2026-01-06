# 📊 Risk Scoring Calculations - Detailed Formulas

This document explains how each risk component is calculated in the loan risk scoring system.

---

## 🎯 Risk Score Overview

**Total Risk Score = Sum of all component risks (0-100)**

```
Risk Score = Surplus Risk + FOIR Risk + Expense Risk + Salary Risk + Discipline Risk
```

---

## 1️⃣ Surplus Ratio Risk (0-30 points)

### Formula

```python
surplus_ratio = monthly_surplus / monthly_income

where:
  monthly_surplus = monthly_income - monthly_expense
  monthly_income = average of all monthly credits (deposits)
  monthly_expense = average of all monthly debits (withdrawals)
```

### Risk Scoring Table

| Surplus Ratio | Risk Score | Interpretation |
| ------------- | ---------- | -------------- |
| ≥ 0.4 (40%)   | 0          | Excellent - High savings rate |
| 0.3 - 0.39    | 10         | Good - Adequate savings |
| 0.2 - 0.29    | 20         | Moderate - Low savings |
| < 0.2 (<20%)  | 30         | Poor - Very low savings |

### Example Calculation

```
Monthly Income: INR 200,000
Monthly Expense: INR 150,000
Monthly Surplus: 200,000 - 150,000 = INR 50,000

Surplus Ratio = 50,000 / 200,000 = 0.25 (25%)

Since 0.25 is in range 0.2-0.29:
→ Surplus Risk = 20 points
```

### Why This Matters

- **High surplus ratio (≥40%)**: Customer saves well, can handle loan repayments
- **Low surplus ratio (<20%)**: Customer spends most income, risky for loan

---

## 2️⃣ FOIR Risk (0-25 points)

### Formula

```python
FOIR = existing_EMI / monthly_income

where:
  existing_EMI = sum of all existing loan EMIs (from credit bureau)
  monthly_income = average monthly income
```

**Note**: Currently defaults to 0 if credit bureau data not available.

### Risk Scoring Table

| FOIR   | Risk Score | Interpretation |
| ------ | ---------- | -------------- |
| ≤ 30%  | 0          | Excellent - Low debt burden |
| 31-40% | 10         | Good - Manageable debt |
| 41-50% | 20         | Moderate - High debt burden |
| > 50%  | 25         | Poor - Very high debt burden |

### Example Calculation

```
Monthly Income: INR 200,000
Existing EMI (Car Loan): INR 50,000
Existing EMI (Personal Loan): INR 20,000
Total Existing EMI: INR 70,000

FOIR = 70,000 / 200,000 = 0.35 (35%)

Since 0.35 is in range 31-40%:
→ FOIR Risk = 10 points
```

### Why This Matters

- **FOIR ≤ 30%**: Customer has low existing debt, can take new loan
- **FOIR > 50%**: Customer already over-leveraged, risky for new loan

---

## 3️⃣ Expense Ratio Risk (0-20 points)

### Formula

```python
expense_ratio = monthly_expense / monthly_income

where:
  monthly_expense = average of all monthly debits (withdrawals)
  monthly_income = average of all monthly credits (deposits)
```

### Risk Scoring Table

| Expense Ratio | Risk Score | Interpretation |
| ------------- | ---------- | -------------- |
| ≤ 60%         | 0          | Excellent - Low spending |
| 61-75%        | 10         | Good - Moderate spending |
| 76-85%        | 15         | Moderate - High spending |
| > 85%         | 20         | Poor - Very high spending |

### Example Calculation

```
Monthly Income: INR 200,000
Monthly Expense: INR 170,000

Expense Ratio = 170,000 / 200,000 = 0.85 (85%)

Since 0.85 is in range 76-85%:
→ Expense Risk = 15 points
```

### Why This Matters

- **Expense Ratio ≤ 60%**: Customer spends wisely, has buffer
- **Expense Ratio > 85%**: Customer spends almost all income, risky

---

## 4️⃣ Salary Stability Risk (0-15 points)

### Formula

```python
salary_consistency = months_with_salary / total_months

where:
  months_with_salary = number of months with salary credit detected
  total_months = total number of months in statement period
```

### Salary Detection Logic

A transaction is considered "salary" if:
- It's a credit (deposit) transaction
- Amount ≥ 80% of minimum salary threshold (INR 16,000)
- It's the largest credit in that month
- Amount ≥ 90% of the maximum credit in that month

### Risk Scoring Table

| Consistency | Risk Score | Interpretation |
| ----------- | ---------- | -------------- |
| ≥ 0.9 (90%) | 0          | Excellent - Very stable income |
| 0.7 - 0.89  | 5          | Good - Mostly stable income |
| 0.5 - 0.69  | 10         | Moderate - Irregular income |
| < 0.5 (<50%)| 15         | Poor - Very irregular income |

### Example Calculation

```
Total Months in Statement: 12 months
Months with Salary Detected: 10 months

Salary Consistency = 10 / 12 = 0.833 (83.3%)

Since 0.833 is in range 0.7-0.89:
→ Salary Risk = 5 points
```

### Why This Matters

- **Consistency ≥ 90%**: Regular salary, stable income source
- **Consistency < 50%**: Irregular income, unreliable for loan repayment

---

## 5️⃣ Banking Discipline Risk (0-10 points + EMI Penalty)

### Formula

```python
discipline_risk = negative_balance_risk + emi_bounce_penalty

where:
  negative_balance_risk = based on days with negative balance
  emi_bounce_penalty = +10 if any EMI bounce detected
```

### Negative Balance Risk

| Condition           | Risk Score |
| ------------------- | ---------- |
| No negative balance | 0          |
| 1-5 days negative   | 5          |
| >5 days negative    | 10         |

### EMI Bounce Penalty

| Condition      | Additional Risk |
| -------------- | --------------- |
| No EMI bounce  | 0               |
| Any EMI bounce | +10 (hard penalty) |

**Note**: EMI bounce detection currently defaults to 0 (would come from credit bureau in production).

### Example Calculation

```
Days with Negative Balance: 3 days
EMI Bounce Count: 0

Negative Balance Risk = 5 points (1-5 days)
EMI Bounce Penalty = 0 points

Total Discipline Risk = 5 + 0 = 5 points
```

### Example with EMI Bounce

```
Days with Negative Balance: 0 days
EMI Bounce Count: 1

Negative Balance Risk = 0 points
EMI Bounce Penalty = 10 points (hard penalty)

Total Discipline Risk = 0 + 10 = 10 points
```

### Why This Matters

- **No negative balance**: Good banking discipline
- **EMI bounce**: Serious red flag - indicates inability to repay existing loans

---

## 📊 Complete Example Calculation

### Customer Financial Data

```
Monthly Income: INR 197,460.51
Monthly Expense: INR 190,172.22
Monthly Surplus: INR 7,288.29
Total Months: 12
Months with Salary: 10
Days with Negative Balance: 0
Existing EMI: INR 0 (no existing loans)
EMI Bounce Count: 0
```

### Step-by-Step Calculation

#### 1. Surplus Ratio Risk

```
Surplus Ratio = 7,288.29 / 197,460.51 = 0.037 (3.7%)

Since 0.037 < 0.2:
→ Surplus Risk = 30 points
```

#### 2. FOIR Risk

```
FOIR = 0 / 197,460.51 = 0 (0%)

Since 0 ≤ 30%:
→ FOIR Risk = 0 points
```

#### 3. Expense Ratio Risk

```
Expense Ratio = 190,172.22 / 197,460.51 = 0.963 (96.3%)

Since 0.963 > 0.85:
→ Expense Risk = 20 points
```

#### 4. Salary Stability Risk

```
Salary Consistency = 10 / 12 = 0.833 (83.3%)

Since 0.833 is in range 0.7-0.89:
→ Salary Risk = 5 points
```

#### 5. Banking Discipline Risk

```
Negative Balance Days: 0
EMI Bounce Count: 0

Negative Balance Risk = 0 points
EMI Bounce Penalty = 0 points
→ Discipline Risk = 0 points
```

### Total Risk Score

```
Total Risk = 30 + 0 + 20 + 5 + 0 = 55 points
```

### Decision

```
Risk Score: 55/100
Since 55 is in range 41-60:
→ Decision: Borderline
→ Interest Range: 16-18%
→ Risk Level: Moderate
```

---

## 🔢 Loan Affordability Calculations

### Maximum Affordable EMI

```python
max_affordable_emi = monthly_surplus × 0.5

where:
  0.5 = safety margin (50% of surplus reserved for emergencies)
```

**Example:**
```
Monthly Surplus: INR 7,288.29
Max Affordable EMI = 7,288.29 × 0.5 = INR 3,644.15
```

### Maximum Loan Amount

```python
max_loan_amount = min(
    max_affordable_emi × tenure_months,
    monthly_income × 15
)

where:
  tenure_months = loan tenure in months (default: 60 months)
  15 = income multiplier (standard bank practice)
```

**Example:**
```
Max Affordable EMI: INR 3,644.15
Tenure: 60 months
Monthly Income: INR 197,460.51

EMI-based: 3,644.15 × 60 = INR 218,649
Income-based: 197,460.51 × 15 = INR 2,961,907.65

Max Loan Amount = min(218,649, 2,961,907.65) = INR 218,649
```

---

## 📈 Risk Score to Decision Mapping

| Risk Score | Decision     | Interest Rate | Risk Level |
| ---------- | ------------ | ------------- | ---------- |
| 0-20       | Auto-Approve | 10-12%        | Excellent  |
| 21-40      | Approve      | 13-15%        | Good       |
| 41-60      | Borderline   | 16-18%        | Moderate   |
| 61-75      | High Risk    | Manual Review | High       |
| 76-100     | Reject       | N/A           | Very High  |

---

## 🎓 Key Insights

1. **Surplus Ratio is Most Important** (30 points) - Shows ability to save
2. **FOIR is Critical** (25 points) - Shows existing debt burden
3. **Expense Ratio Matters** (20 points) - Shows spending discipline
4. **Salary Stability** (15 points) - Shows income reliability
5. **Banking Discipline** (10 points) - Shows financial responsibility

### Red Flags

- **Surplus Ratio < 20%**: Customer spends too much
- **FOIR > 50%**: Customer over-leveraged
- **Expense Ratio > 85%**: Customer lives paycheck to paycheck
- **EMI Bounce**: Serious red flag - immediate rejection consideration

---

## 🔧 Implementation Notes

### Current Limitations

1. **FOIR**: Defaults to 0 (no credit bureau integration)
2. **EMI Bounce**: Defaults to 0 (no credit bureau integration)
3. **Salary Detection**: Uses heuristics (may miss some salary patterns)

### Production Enhancements

1. **Credit Bureau Integration**: Get real FOIR and EMI bounce data
2. **Advanced Salary Detection**: Use ML to identify salary patterns
3. **Transaction Categorization**: Better expense categorization
4. **Seasonal Adjustments**: Account for seasonal income variations

---

## 📝 Summary

The risk scoring system uses **5 key financial metrics** to compute a **0-100 risk score**:

1. **Surplus Ratio** (30 pts) - Savings capacity
2. **FOIR** (25 pts) - Existing debt burden
3. **Expense Ratio** (20 pts) - Spending discipline
4. **Salary Stability** (15 pts) - Income reliability
5. **Banking Discipline** (10 pts) - Financial responsibility

**Total: 100 points**

Lower score = Lower risk = Better loan terms
Higher score = Higher risk = Higher interest or rejection

