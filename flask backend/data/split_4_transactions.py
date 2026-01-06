"""
Split CSV file for customers with exactly 4 transactions
Creates separate CSV files for each customer with 4 transactions
"""

import pandas as pd
import os
from pathlib import Path

# Configuration
INPUT_CSV = 'bank_transactions.csv'
OUTPUT_DIR = 'split_4_transactions'
TARGET_TRANSACTION_COUNT = 4

def split_4_transaction_customers():
    """Split CSV file into separate files for customers with exactly 4 transactions."""
    
    # Read CSV file
    print(f"Reading CSV file: {INPUT_CSV}...")
    df = pd.read_csv(INPUT_CSV)
    
    print(f"Total rows: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    
    # Count transactions per customer
    transaction_counts = df.groupby('CustomerID').size()
    print(f"\nTotal unique customers: {len(transaction_counts):,}")
    
    # Filter customers with exactly 4 transactions
    customers_with_4 = transaction_counts[transaction_counts == TARGET_TRANSACTION_COUNT].index
    print(f"\nCustomers with exactly {TARGET_TRANSACTION_COUNT} transactions: {len(customers_with_4):,}")
    
    if len(customers_with_4) == 0:
        print(f"\n✗ No customers found with exactly {TARGET_TRANSACTION_COUNT} transactions!")
        return []
    
    # Create output directory
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(exist_ok=True)
    print(f"\nOutput directory: {output_path.absolute()}")
    
    print(f"\nCreating CSV files for {len(customers_with_4):,} customers...")
    print("-" * 60)
    
    created_files = []
    
    for idx, customer_id in enumerate(customers_with_4, 1):
        # Filter data for this customer
        customer_df = df[df['CustomerID'] == customer_id].copy()
        
        # Create filename
        output_file = output_path / f'customer_{customer_id}.csv'
        
        # Save to CSV
        customer_df.to_csv(output_file, index=False)
        
        created_files.append(str(output_file))
        
        # Show progress every 100 customers
        if idx % 100 == 0 or idx == len(customers_with_4):
            print(f"Progress: {idx:,}/{len(customers_with_4):,} customers processed...")
    
    print("-" * 60)
    print(f"\n✓ Successfully created {len(created_files):,} CSV files!")
    print(f"\nFiles saved in: {output_path.absolute()}")
    print(f"\nSample files (first 5):")
    for file in created_files[:5]:
        print(f"  - {file}")
    if len(created_files) > 5:
        print(f"  ... and {len(created_files) - 5:,} more files")
    
    return created_files

if __name__ == '__main__':
    try:
        split_4_transaction_customers()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

