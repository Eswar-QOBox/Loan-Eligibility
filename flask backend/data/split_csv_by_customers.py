"""
Split CSV file by Customer IDs
Creates separate CSV files for each customer
"""

import pandas as pd
import os
from pathlib import Path

# Configuration
INPUT_CSV = 'bank_transactions.csv'
OUTPUT_DIR = 'split_customers'
NUM_CUSTOMERS = 2  # Minimum number of customers to extract

def split_csv_by_customers():
    """Split CSV file into separate files for each customer."""
    
    # Read CSV file
    print(f"Reading CSV file: {INPUT_CSV}...")
    df = pd.read_csv(INPUT_CSV)
    
    print(f"Total rows: {len(df):,}")
    print(f"Total columns: {len(df.columns)}")
    
    # Get unique customer IDs
    customer_ids = df['CustomerID'].unique()
    print(f"\nTotal unique customers: {len(customer_ids):,}")
    
    # Create output directory
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(exist_ok=True)
    print(f"\nOutput directory: {output_path.absolute()}")
    
    # Split for first N customers (or all if less than N)
    customers_to_process = customer_ids[:max(NUM_CUSTOMERS, len(customer_ids))]
    
    print(f"\nCreating CSV files for {len(customers_to_process)} customers...")
    print("-" * 60)
    
    created_files = []
    
    for idx, customer_id in enumerate(customers_to_process, 1):
        # Filter data for this customer
        customer_df = df[df['CustomerID'] == customer_id].copy()
        
        # Create filename
        output_file = output_path / f'customer_{customer_id}.csv'
        
        # Save to CSV
        customer_df.to_csv(output_file, index=False)
        
        created_files.append(str(output_file))
        
        print(f"{idx}. Customer {customer_id}: {len(customer_df):,} transactions")
        print(f"   Saved to: {output_file}")
    
    print("-" * 60)
    print(f"\n✓ Successfully created {len(created_files)} CSV files!")
    print(f"\nFiles saved in: {output_path.absolute()}")
    print("\nCreated files:")
    for file in created_files:
        print(f"  - {file}")
    
    return created_files

if __name__ == '__main__':
    try:
        split_csv_by_customers()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

