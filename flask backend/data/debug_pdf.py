"""
Debug script to see what's actually in the ICICI PDF
"""

import sys
from pathlib import Path

try:
    import pdfplumber
except ImportError:
    print("Installing pdfplumber...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pdfplumber"])
    import pdfplumber

pdf_path = Path(__file__).parent / "ICICI_Salary_Account_1_yr_Statement.pdf"

print(f"Reading PDF: {pdf_path}")
print("=" * 80)

with pdfplumber.open(str(pdf_path)) as pdf:
    print(f"Total pages: {len(pdf.pages)}\n")
    
    # Check first few pages
    for page_num in range(min(3, len(pdf.pages))):
        page = pdf.pages[page_num]
        print(f"\n{'='*80}")
        print(f"PAGE {page_num + 1}")
        print(f"{'='*80}")
        
        # Try extracting tables
        tables = page.extract_tables()
        if tables:
            print(f"\nFound {len(tables)} table(s) on page {page_num + 1}")
            for i, table in enumerate(tables):
                print(f"\nTable {i+1} (first 5 rows):")
                for row_idx, row in enumerate(table[:5]):
                    print(f"  Row {row_idx}: {row}")
        
        # Extract text
        text = page.extract_text()
        if text:
            print(f"\nText content (first 1000 chars):")
            print(text[:1000])
            print("\n...")
        
        # Try to find transaction-like patterns
        if text:
            lines = text.split('\n')
            print(f"\nTotal lines: {len(lines)}")
            print("\nFirst 20 lines:")
            for i, line in enumerate(lines[:20]):
                print(f"  {i+1}: {line}")

