# ICICI PDF Statement Processing

This guide explains how to process ICICI bank statement PDFs and generate loan eligibility predictions.

## Format

The ICICI PDF should have the following columns:
- **DATE**: Transaction date
- **MODE**: Transaction mode (e.g., NEFT, IMPS, UPI, etc.)
- **PARTICULARS**: Transaction description
- **DEPOSITS**: Credit amount
- **WITHDRAWALS**: Debit amount
- **BALANCE**: Account balance after transaction

## Quick Start

### Option 1: Using the automated script

```bash
cd "e:\Interview\flask backend\data"
python process_icici_pdf.py
```

This will:
1. Convert PDF to CSV
2. Generate loan eligibility prediction
3. Save results to CSV files

### Option 2: Manual conversion

#### Step 1: Convert PDF to CSV

```bash
python pdf_to_csv_converter.py ICICI_Salary_Account_1_yr_Statement.pdf -o icici_transactions.csv -c ICICI001 --dob "01/01/1990" --gender M --location MUMBAI
```

Parameters:
- `-o, --output`: Output CSV file path (optional)
- `-c, --customer-id`: Customer ID (default: ICICI001)
- `--dob`: Date of Birth in DD/MM/YYYY format
- `--gender`: M or F
- `--location`: Customer location (e.g., MUMBAI)

#### Step 2: Generate Prediction

Once you have the CSV, use the API or process script:

**Using API:**
```python
import requests

# Upload CSV and get prediction
with open('icici_transactions.csv', 'rb') as f:
    response = requests.post(
        'http://localhost:5000/upload-csv',
        files={'file': f}
    )
    print(response.json())
```

**Using process script:**
```bash
cd "e:\Interview\flask backend"
python -m data_analysis.process_loan_data icici_transactions.csv output_prediction.csv
```

## Output

The conversion will create:
1. **Transactions CSV**: Standard format with all transactions
2. **Loan Prediction CSV**: Contains eligibility prediction, score, and financial metrics

## Troubleshooting

### PDF parsing issues
- Make sure the PDF is not password protected
- Ensure the PDF has the standard ICICI format with all 6 columns
- Check that dates are in readable format

### Date format issues
- Supported formats: DD/MM/YYYY, DD/MM/YY, DD-MM-YYYY
- If dates fail to parse, check the actual format in your PDF

### Amount parsing issues
- Amounts should be numeric (commas are automatically handled)
- Empty amounts are treated as 0

## Example

```bash
# Convert PDF
python pdf_to_csv_converter.py ICICI_Salary_Account_1_yr_Statement.pdf \
    -c ICICI001 \
    --dob "15/06/1990" \
    --gender M \
    --location MUMBAI

# Generate prediction
python -m data_analysis.process_loan_data \
    ICICI_Salary_Account_1_yr_Statement_transactions.csv \
    icici_prediction.csv
```

