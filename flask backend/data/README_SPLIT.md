# CSV Split Script

## How to Use

1. **Navigate to the data folder:**
   ```bash
   cd "flask backend/data"
   ```

2. **Run the split script:**
   ```bash
   python split_csv_by_customers.py
   ```

3. **Output:**
   - Creates a `split_customers/` folder
   - Generates separate CSV files for each customer
   - Files named: `customer_CUSTOMERID.csv`

## Configuration

Edit `split_csv_by_customers.py` to change:
- `NUM_CUSTOMERS = 2` - Number of customers to extract (default: 2)
- `INPUT_CSV = 'bank_transactions.csv'` - Input file name
- `OUTPUT_DIR = 'split_customers'` - Output directory name

## Example Output

```
Reading CSV file: bank_transactions.csv...
Total rows: 1,048,567
Total columns: 9

Total unique customers: 150,000

Output directory: E:\Interview\flask backend\data\split_customers

Creating CSV files for 2 customers...
------------------------------------------------------------
1. Customer C5841053: 150 transactions
   Saved to: split_customers/customer_C5841053.csv
2. Customer C2142763: 200 transactions
   Saved to: split_customers/customer_C2142763.csv
------------------------------------------------------------

✓ Successfully created 2 CSV files!
```

## Files Created

After running, you'll have:
- `split_customers/customer_C5841053.csv`
- `split_customers/customer_C2142763.csv`

These files can be uploaded to your Flutter web app!

