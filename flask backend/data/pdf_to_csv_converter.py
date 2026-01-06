"""
PDF to CSV Converter for ICICI Bank Statements
Extracts transaction data from ICICI PDF statements and converts to CSV format
"""

import pandas as pd
import re
from datetime import datetime
from pathlib import Path
import sys

try:
    import pdfplumber
except ImportError:
    print("Installing pdfplumber...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfplumber"])
    import pdfplumber


def extract_transactions_from_pdf(pdf_path: str) -> pd.DataFrame:
    """
    Extract transaction data from ICICI bank statement PDF.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        DataFrame with transaction data
    """
    transactions = []
    
    print(f"Reading PDF: {pdf_path}...")
    
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            print(f"Processing page {page_num}...")
            
            # Try extracting tables first (more reliable for structured data)
            tables = page.extract_tables()
            page_transactions = []
            
            if tables:
                # Look for transaction table (has DATE, MODE, PARTICULARS, etc.)
                for table in tables:
                    if len(table) > 0 and len(table[0]) >= 6:
                        # Check if this looks like the transaction table
                        header = [str(cell).upper() if cell else '' for cell in table[0]]
                        if 'DATE' in header and 'MODE' in header:
                            print(f"  Found transaction table with {len(table)} rows")
                            table_transactions = parse_icici_table(table)
                            if table_transactions:
                                page_transactions.extend(table_transactions)
            
            # Always try text extraction as well (tables might miss data)
            text = page.extract_text()
            if text:
                text_transactions = parse_icici_transactions(text)
                if text_transactions:
                    # Merge with table transactions, avoiding duplicates
                    existing_dates = {t['Date'] for t in page_transactions}
                    for txn in text_transactions:
                        if txn['Date'] not in existing_dates:
                            page_transactions.append(txn)
            
            if page_transactions:
                transactions.extend(page_transactions)
                print(f"  Extracted {len(page_transactions)} transactions from page {page_num}")
    
    if not transactions:
        raise ValueError("No transactions found in PDF. Please check the PDF format.")
    
    print(f"Extracted {len(transactions)} transactions")
    
    # Convert to DataFrame
    df = pd.DataFrame(transactions)
    return df


def parse_icici_table(table: list) -> list:
    """
    Parse ICICI transaction table extracted from PDF.
    
    Args:
        table: List of rows from extracted table
        
    Returns:
        List of transaction dictionaries
    """
    transactions = []
    
    if len(table) < 2:  # Need at least header + 1 data row
        return transactions
    
    # Find header row
    header_row = None
    for i, row in enumerate(table):
        if row and len(row) >= 6:
            header = [str(cell).upper().strip() if cell else '' for cell in row]
            if 'DATE' in header and 'MODE' in header:
                header_row = i
                break
    
    if header_row is None:
        return transactions
    
    # Get column indices
    header = [str(cell).upper().strip() if cell else '' for cell in table[header_row]]
    date_idx = next((i for i, h in enumerate(header) if 'DATE' in h), 0)
    mode_idx = next((i for i, h in enumerate(header) if 'MODE' in h), 1)
    particulars_idx = next((i for i, h in enumerate(header) if 'PARTICULARS' in h), 2)
    deposits_idx = next((i for i, h in enumerate(header) if 'DEPOSITS' in h), 3)
    withdrawals_idx = next((i for i, h in enumerate(header) if 'WITHDRAWALS' in h), 4)
    balance_idx = next((i for i, h in enumerate(header) if 'BALANCE' in h), 5)
    
    # Process data rows
    for row_idx in range(header_row + 1, len(table)):
        row = table[row_idx]
        
        if not row or len(row) <= max(date_idx, mode_idx, balance_idx):
            continue
        
        try:
            # Extract date
            date_str = str(row[date_idx]).strip() if date_idx < len(row) and row[date_idx] else ""
            if not date_str or date_str.upper() in ['DATE', '']:
                continue
            
            # Skip B/F (brought forward) entries or other non-transaction rows
            if date_str.upper() in ['B/F', 'C/F', 'BALANCE']:
                continue
            
            # Parse date (format: DD-MM-YYYY)
            try:
                transaction_date = datetime.strptime(date_str, '%d-%m-%Y')
            except:
                try:
                    transaction_date = pd.to_datetime(date_str, errors='coerce')
                except:
                    continue
            
            if pd.isna(transaction_date):
                continue
            
            # Extract mode
            mode = str(row[mode_idx]).strip() if mode_idx < len(row) and row[mode_idx] else ""
            
            # Extract particulars (may span multiple cells)
            particulars = ""
            if particulars_idx < len(row):
                # Get all cells from particulars to before deposits
                for idx in range(particulars_idx, min(deposits_idx, len(row))):
                    if row[idx]:
                        particulars += " " + str(row[idx]).strip()
            particulars = particulars.strip()
            
            # Extract deposits
            deposits_str = str(row[deposits_idx]).strip() if deposits_idx < len(row) and row[deposits_idx] else "0"
            deposits = parse_amount(deposits_str)
            
            # Extract withdrawals
            withdrawals_str = str(row[withdrawals_idx]).strip() if withdrawals_idx < len(row) and row[withdrawals_idx] else "0"
            withdrawals = parse_amount(withdrawals_str)
            
            # Extract balance
            balance_str = str(row[balance_idx]).strip() if balance_idx < len(row) and row[balance_idx] else "0"
            balance = parse_amount(balance_str)
            
            # Format date for CSV (DD/MM/YY format)
            formatted_date = transaction_date.strftime('%d/%m/%y')
            
            transaction = {
                'Date': formatted_date,
                'Mode': mode,
                'Particulars': particulars,
                'Deposits': deposits,
                'Withdrawals': withdrawals,
                'Balance': balance
            }
            
            transactions.append(transaction)
            
        except Exception as e:
            # Skip this row if parsing fails
            continue
    
    return transactions


def parse_icici_transactions(text: str) -> list:
    """
    Parse ICICI bank statement text to extract transaction details.
    
    ICICI format: DATE | MODE | PARTICULARS | DEPOSITS | WITHDRAWALS | BALANCE
    Date format: DD-MM-YYYY (e.g., 01-04-2022)
    
    Args:
        text: Extracted text from PDF page
        
    Returns:
        List of transaction dictionaries
    """
    transactions = []
    lines = text.split('\n')
    
    # Skip header lines
    header_keywords = ['DATE', 'MODE', 'PARTICULARS', 'DEPOSITS', 'WITHDRAWALS', 'BALANCE', 
                       'STATEMENT OF TRANSACTIONS', 'ACCOUNT DETAILS']
    
    # Pattern to match date at start of line: DD-MM-YYYY
    date_pattern = re.compile(r'^(\d{2}-\d{2}-\d{4})')
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if not line:
            i += 1
            continue
        
        # Skip header rows
        if any(keyword in line.upper() for keyword in header_keywords):
            i += 1
            continue
        
        # Check if line starts with a date (DD-MM-YYYY format)
        date_match = date_pattern.match(line)
        if not date_match:
            i += 1
            continue
        
        # Found a transaction line starting with date
        date_str = date_match.group(1)
        
        try:
            # Parse date (DD-MM-YYYY format)
            transaction_date = datetime.strptime(date_str, '%d-%m-%Y')
            
            # The rest of the line contains: MODE | PARTICULARS | DEPOSITS | WITHDRAWALS | BALANCE
            # Remove the date part
            remaining = line[len(date_str):].strip()
            
            # Split by multiple spaces (at least 2 spaces) to separate columns
            # But be careful - PARTICULARS might contain spaces
            # Pattern: date, then mode (short), then particulars (variable), then amounts
            
            # ICICI format: DATE | MODE | PARTICULARS | DEPOSITS | WITHDRAWALS | BALANCE
            # Extract amounts from the end - they're the last 1-3 numbers with commas
            
            # Find all potential amounts (numbers with commas)
            # Pattern: digits, possibly with commas, possibly with decimals
            amount_pattern = r'([\d]{1,2}(?:,\d{2,3})*(?:\.\d{2})?)'
            all_matches = list(re.finditer(amount_pattern, remaining))
            
            if not all_matches:
                i += 1
                continue
            
            # Get amounts from the end (rightmost matches)
            # Take last 3 matches as DEPOSITS, WITHDRAWALS, BALANCE
            end_matches = all_matches[-3:] if len(all_matches) >= 3 else all_matches
            
            # Extract amounts and filter by reasonable size
            amounts = []
            for match in end_matches:
                amt_str = match.group(1)
                cleaned = amt_str.replace(',', '')
                try:
                    val = float(cleaned)
                    # Filter: reasonable transaction amounts (exclude transaction IDs which are usually 9+ digits without commas)
                    if val > 0 and (',' in amt_str or val < 1000000):  # Has comma or reasonable size
                        amounts.append(amt_str)
                except:
                    pass
            
            if len(amounts) < 1:  # Need at least balance
                i += 1
                continue
            
            # Last amount is always balance
            balance = parse_amount(amounts[-1])
            
            deposits = 0
            withdrawals = 0
            
            if len(amounts) >= 3:
                # We have deposits, withdrawals, and balance
                deposits = parse_amount(amounts[-3])
                withdrawals = parse_amount(amounts[-2])
            elif len(amounts) == 2:
                # We have either deposit or withdrawal, and balance
                if 'B/F' in remaining.upper():
                    # Brought forward - no deposits or withdrawals
                    deposits = 0
                    withdrawals = 0
                else:
                    # Amount before balance is usually withdrawal
                    withdrawals = parse_amount(amounts[-2])
            
            # Extract mode (usually 1-2 words after date, before particulars)
            # Mode is typically: B/F, ACH/TP, UPI, CMS TRANSACTION, etc.
            mode = ""
            mode_patterns = [
                r'B/F',
                r'ACH/TP',
                r'UPI',
                r'CMS\s+TRANSACTION',
                r'NEFT',
                r'IMPS',
                r'RTGS',
            ]
            
            for pattern in mode_patterns:
                match = re.search(pattern, remaining, re.IGNORECASE)
                if match:
                    mode = match.group(0)
                    break
            
            # Extract particulars (everything between mode and amounts)
            # Remove amounts and mode from remaining to get particulars
            particulars = remaining
            # Remove mode
            if mode:
                particulars = re.sub(re.escape(mode), '', particulars, count=1, flags=re.IGNORECASE)
            # Remove amounts
            for amount in amounts:
                particulars = re.sub(re.escape(amount), '', particulars, count=1)
            # Clean up extra spaces
            particulars = re.sub(r'\s+', ' ', particulars).strip()
            
            # Handle multi-line transactions (if next line doesn't start with date)
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if next_line and not date_pattern.match(next_line):
                    # This is continuation of particulars
                    particulars += " " + next_line
                    i += 1  # Skip the continuation line
            
            # Format date for CSV (DD/MM/YY format)
            formatted_date = transaction_date.strftime('%d/%m/%y')
            
            transaction = {
                'Date': formatted_date,
                'Mode': mode,
                'Particulars': particulars,
                'Deposits': deposits,
                'Withdrawals': withdrawals,
                'Balance': balance
            }
            
            transactions.append(transaction)
            
        except Exception as e:
            # Skip this line if parsing fails
            pass
        
        i += 1
    
    return transactions


def parse_amount(amount_str: str) -> float:
    """
    Parse amount string (handles commas, decimals, etc.)
    
    Args:
        amount_str: Amount as string (e.g., "1,23,456.78" or "1234.50")
        
    Returns:
        Amount as float
    """
    if not amount_str or amount_str.strip() == '' or amount_str.strip() == '-':
        return 0.0
    
    # Remove commas and spaces
    cleaned = amount_str.replace(',', '').replace(' ', '').strip()
    
    try:
        return float(cleaned)
    except:
        return 0.0


def convert_to_standard_format(df: pd.DataFrame, customer_id: str = "ICICI001", 
                               customer_info: dict = None) -> pd.DataFrame:
    """
    Convert extracted transactions to standard CSV format expected by the system.
    
    Args:
        df: DataFrame with extracted transactions (ICICI format)
        customer_id: Customer ID to assign
        customer_info: Dictionary with customer info (DOB, Gender, Location)
        
    Returns:
        DataFrame in standard format
    """
    if customer_info is None:
        customer_info = {
            'DOB': '01/01/1990',
            'Gender': 'M',
            'Location': 'MUMBAI'
        }
    
    # Create standard format DataFrame
    standard_df = pd.DataFrame()
    
    # Map columns
    standard_df['TransactionID'] = [f'T{i+1}' for i in range(len(df))]
    standard_df['CustomerID'] = customer_id
    standard_df['CustomerDOB'] = customer_info['DOB']
    standard_df['CustGender'] = customer_info['Gender']
    standard_df['CustLocation'] = customer_info['Location']
    
    # Balance from ICICI format
    if 'Balance' in df.columns:
        standard_df['CustAccountBalance'] = df['Balance'].fillna(0)
    else:
        raise ValueError("Balance column not found in extracted data")
    
    # Date from ICICI format
    if 'Date' in df.columns:
        standard_df['TransactionDate'] = df['Date']
    else:
        raise ValueError("Date column not found in extracted data")
    
    # Time (set default or extract if available)
    standard_df['TransactionTime'] = '120000'  # Default noon
    
    # Transaction amount: Use balance changes to determine credit/debit
    # Positive = credit/deposit, Negative = debit/withdrawal
    if 'Deposits' in df.columns and 'Withdrawals' in df.columns and 'Balance' in df.columns:
        deposits = df['Deposits'].fillna(0)
        withdrawals = df['Withdrawals'].fillna(0)
        balances = df['Balance'].fillna(0)
        
        # Calculate balance change to determine transaction type
        # Sort by date to ensure proper order
        df_sorted = df.copy()
        df_sorted['Balance'] = balances
        df_sorted = df_sorted.sort_values('Date')
        
        # Calculate previous balance
        df_sorted['PrevBalance'] = df_sorted['Balance'].shift(1)
        df_sorted['BalanceChange'] = df_sorted['Balance'] - df_sorted['PrevBalance']
        
        # Determine transaction amount based on balance change
        def calculate_transaction_amount(row):
            balance_change = row['BalanceChange']
            dep = row['Deposits'] if pd.notna(row['Deposits']) else 0
            wd = row['Withdrawals'] if pd.notna(row['Withdrawals']) else 0
            
            # If balance increased, it's a credit (use deposit amount or balance change)
            if balance_change > 0:
                # Use deposit if available and reasonable, otherwise use balance change
                if dep > 0 and dep <= balance_change * 1.1:  # Deposit within 10% of balance change
                    return dep
                else:
                    return balance_change
            # If balance decreased, it's a debit (use withdrawal amount or balance change)
            elif balance_change < 0:
                # Use withdrawal if available and reasonable, otherwise use balance change
                if wd > 0 and wd <= abs(balance_change) * 1.1:  # Withdrawal within 10% of balance change
                    return -wd
                else:
                    return balance_change
            # If balance unchanged, check deposits/withdrawals
            else:
                if dep > 0 and wd == 0:
                    return dep
                elif wd > 0 and dep == 0:
                    return -wd
                elif dep > wd:
                    return dep - wd
                else:
                    return 0.0
        
        # Apply calculation
        standard_df['TransactionAmount (INR)'] = df_sorted.apply(calculate_transaction_amount, axis=1)
    else:
        raise ValueError("Deposits, Withdrawals, or Balance columns not found in extracted data")
    
    return standard_df


def process_icici_pdf(pdf_path: str, output_csv_path: str = None, 
                     customer_id: str = "ICICI001", customer_info: dict = None):
    """
    Complete pipeline: Extract from PDF and save as CSV.
    
    Args:
        pdf_path: Path to ICICI PDF file
        output_csv_path: Path to save CSV (optional)
        customer_id: Customer ID
        customer_info: Customer information dictionary
    """
    # Extract transactions
    df = extract_transactions_from_pdf(pdf_path)
    
    # Convert to standard format
    standard_df = convert_to_standard_format(df, customer_id, customer_info)
    
    # Save to CSV
    if output_csv_path is None:
        pdf_file = Path(pdf_path)
        output_csv_path = pdf_file.parent / f"{pdf_file.stem}_transactions.csv"
    
    standard_df.to_csv(output_csv_path, index=False)
    print(f"\nSUCCESS: Successfully converted PDF to CSV!")
    print(f"Output file: {output_csv_path}")
    print(f"Total transactions: {len(standard_df)}")
    
    return standard_df


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Convert ICICI PDF statement to CSV')
    parser.add_argument('pdf_path', help='Path to ICICI PDF file')
    parser.add_argument('-o', '--output', help='Output CSV file path')
    parser.add_argument('-c', '--customer-id', default='ICICI001', help='Customer ID')
    parser.add_argument('--dob', default='01/01/1990', help='Customer Date of Birth (DD/MM/YYYY)')
    parser.add_argument('--gender', default='M', choices=['M', 'F'], help='Customer Gender')
    parser.add_argument('--location', default='MUMBAI', help='Customer Location')
    
    args = parser.parse_args()
    
    customer_info = {
        'DOB': args.dob,
        'Gender': args.gender,
        'Location': args.location
    }
    
    try:
        df = process_icici_pdf(
            args.pdf_path,
            args.output,
            args.customer_id,
            customer_info
        )
        print("\nSUCCESS: Conversion complete!")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()

