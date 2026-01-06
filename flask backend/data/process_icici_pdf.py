"""
Quick script to process ICICI PDF and generate prediction
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.pdf_to_csv_converter import process_icici_pdf
from data_analysis.process_loan_data import process_and_label

def main():
    # Path to ICICI PDF
    pdf_path = Path(__file__).parent / "ICICI_Salary_Account_1_yr_Statement.pdf"
    
    if not pdf_path.exists():
        print(f"❌ PDF file not found: {pdf_path}")
        return
    
    print("=" * 60)
    print("ICICI PDF to CSV Converter & Loan Prediction")
    print("=" * 60)
    
    # Step 1: Convert PDF to CSV
    print("\nStep 1: Converting PDF to CSV...")
    csv_path = pdf_path.parent / "ICICI_Salary_Account_1_yr_Statement_transactions.csv"
    
    try:
        df = process_icici_pdf(
            str(pdf_path),
            str(csv_path),
            customer_id="ICICI001",
            customer_info={
                'DOB': '01/01/1990',  # Update with actual DOB if known
                'Gender': 'M',  # Update with actual gender if known
                'Location': 'MUMBAI'  # Update with actual location if known
            }
        )
        print(f"SUCCESS: CSV created: {csv_path}")
    except Exception as e:
        print(f"ERROR: Error converting PDF: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 2: Generate loan prediction
    print("\nStep 2: Generating loan eligibility prediction...")
    output_file = pdf_path.parent / "ICICI_loan_prediction.csv"
    
    try:
        process_and_label(
            str(csv_path),
            str(output_file),
            min_salary=20000,
            expense_ratio_threshold=0.65
        )
        print(f"SUCCESS: Prediction complete: {output_file}")
    except Exception as e:
        print(f"ERROR: Error generating prediction: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 60)
    print("SUCCESS: All done! Check the output files:")
    print(f"   - Transactions CSV: {csv_path}")
    print(f"   - Loan Prediction: {output_file}")
    print("=" * 60)

if __name__ == "__main__":
    main()

