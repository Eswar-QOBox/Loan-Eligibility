# Flask API Documentation

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. Health Check

**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "Loan Eligibility Prediction API",
  "version": "1.0.0"
}
```

---

### 2. Predict Loan Eligibility

**POST** `/predict`

Predict loan eligibility for a customer from bank transaction data.

#### Option A: From CSV File Path

**Request:**
```json
{
  "csv_file_path": "path/to/bank_transactions.csv",
  "customer_id": "C123456"  // Optional: specific customer
}
```

**Response:**
```json
{
  "customer_id": "C123456",
  "prediction": "YES",
  "confidence": 0.8,
  "score": 8,
  "max_score": 10,
  "explanation": "Loan Eligibility: YES (Score: 8/10)...",
  "financial_summary": {
    "avg_monthly_income": 50000.0,
    "avg_monthly_expense": 30000.0,
    "avg_monthly_savings": 20000.0,
    "expense_ratio": 0.6,
    "avg_balance": 100000.0,
    "income_stability": 0.15
  },
  "rule_assessment": {
    "income_sufficient": true,
    "expense_ratio_acceptable": true,
    "savings_adequate": true,
    "balance_sufficient": true,
    "income_stable": true
  }
}
```

#### Option B: From Transaction List

**Request:**
```json
{
  "customer_id": "C123456",
  "transactions": [
    {
      "transaction_id": "T1",
      "date": "2024-01-15",
      "amount": 50000,
      "balance": 100000,
      "type": "credit"
    },
    {
      "transaction_id": "T2",
      "date": "2024-01-20",
      "amount": 5000,
      "balance": 95000,
      "type": "debit"
    }
  ],
  "customer_info": {
    "gender": "M",
    "location": "MUMBAI",
    "dob": "1990-01-01"
  }
}
```

**Response:** Same as Option A

---

### 3. Extract Features

**POST** `/extract-features`

Extract financial features from bank transaction data without generating labels.

**Request:**
```json
{
  "csv_file_path": "path/to/bank_transactions.csv",
  "customer_id": "C123456"  // Optional: specific customer
}
```

**Response:**
```json
{
  "total_customers": 1,
  "features": [
    {
      "CustomerID": "C123456",
      "AvgMonthlyIncome": 50000.0,
      "AvgMonthlyExpense": 30000.0,
      "AvgExpenseRatio": 0.6,
      "AvgBalance": 100000.0,
      "IncomeStability": 0.15,
      "MonthsObserved": 6,
      "TotalTransactions": 45
    }
  ]
}
```

---

### 4. Batch Predict

**POST** `/batch-predict`

Predict loan eligibility for multiple customers from CSV file.

**Request:**
```json
{
  "csv_file_path": "path/to/bank_transactions.csv",
  "customer_ids": ["C1", "C2", "C3"]  // Optional: specific customers
}
```

**Response:**
```json
{
  "total_customers": 3,
  "eligible_count": 2,
  "not_eligible_count": 1,
  "results": [
    {
      "customer_id": "C1",
      "prediction": "YES",
      "score": 8,
      "financial_summary": {
        "avg_monthly_income": 50000.0,
        "avg_monthly_expense": 30000.0,
        "expense_ratio": 0.6
      }
    },
    {
      "customer_id": "C2",
      "prediction": "YES",
      "score": 7,
      "financial_summary": {
        "avg_monthly_income": 45000.0,
        "avg_monthly_expense": 28000.0,
        "expense_ratio": 0.62
      }
    },
    {
      "customer_id": "C3",
      "prediction": "NO",
      "score": 5,
      "financial_summary": {
        "avg_monthly_income": 25000.0,
        "avg_monthly_expense": 20000.0,
        "expense_ratio": 0.8
      }
    }
  ]
}
```

---

### 5. Upload CSV

**POST** `/upload-csv`

Upload a CSV file and process it (multipart/form-data).

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: Form data with `file` field containing CSV file

**Response:**
```json
{
  "message": "File processed successfully",
  "uploaded_file": "bank_transactions.csv",
  "output_file": "results/labeled_bank_transactions.csv",
  "total_customers": 150000,
  "eligible": 120000,
  "not_eligible": 30000,
  "eligibility_rate": 80.0
}
```

---

## Error Responses

All endpoints return error responses in this format:

```json
{
  "error": "Error message here",
  "traceback": "Detailed traceback (in debug mode)"
}
```

**Status Codes:**
- `200`: Success
- `400`: Bad Request (invalid input)
- `404`: Not Found (file/customer not found)
- `500`: Internal Server Error

---

## Example Usage (Python)

```python
import requests

# Health check
response = requests.get("http://localhost:5000/health")
print(response.json())

# Predict from CSV
payload = {
    "csv_file_path": "bank_transactions.csv",
    "customer_id": "C123456"
}
response = requests.post("http://localhost:5000/predict", json=payload)
result = response.json()
print(f"Prediction: {result['prediction']}")
print(f"Score: {result['score']}/10")
```

## Example Usage (cURL)

```bash
# Health check
curl http://localhost:5000/health

# Predict from CSV
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "csv_file_path": "bank_transactions.csv",
    "customer_id": "C123456"
  }'

# Upload CSV file
curl -X POST http://localhost:5000/upload-csv \
  -F "file=@bank_transactions.csv"
```

---

## Notes

1. **Rule-Based System**: Currently using rule-based labeling (not ML). Score-based eligibility:
   - Score ≥ 7 → YES (Eligible)
   - Score < 7 → NO (Not Eligible)

2. **File Paths**: Use absolute paths for CSV files, or relative paths from the Flask app directory.

3. **CORS**: CORS is enabled for Flutter app integration.

4. **File Uploads**: Uploaded files are saved in `uploads/` directory, results in `results/` directory.

