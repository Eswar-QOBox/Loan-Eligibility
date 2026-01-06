"""
Debug script to see table structure
"""

import sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfplumber"])
    import pdfplumber

pdf_path = Path(__file__).parent / "ICICI_Salary_Account_1_yr_Statement.pdf"

print(f"Reading PDF: {pdf_path}\n")

with pdfplumber.open(str(pdf_path)) as pdf:
    # Check page 3 which we know has transactions
    page = pdf.pages[2]  # Page 3 (0-indexed)
    print(f"Page 3 tables:")
    tables = page.extract_tables()
    print(f"Found {len(tables)} table(s)")
    
    for i, table in enumerate(tables):
        print(f"\nTable {i+1}:")
        print(f"  Total rows: {len(table)}")
        print(f"  First 10 rows:")
        for row_idx, row in enumerate(table[:10]):
            print(f"    Row {row_idx}: {row}")

