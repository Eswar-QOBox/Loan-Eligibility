"""
Test script to process PDF and display prediction results
"""
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from data.pdf_to_csv_converter import process_icici_pdf
from data_analysis.feature_extractor import FeatureExtractor
from data_analysis.loan_eligibility import LoanEligibilityLabeler

def main():
    print("=" * 80)
    print("PDF BANK STATEMENT PROCESSING & LOAN PREDICTION")
    print("=" * 80)
    
    # Step 1: Process PDF
    pdf_path = "data/ICICI_Salary_Account_1_yr_Statement.pdf"
    output_csv = "data/test_output.csv"
    
    print(f"\n[1/4] Processing PDF: {pdf_path}")
    print("-" * 80)
    
    try:
        df_transactions = process_icici_pdf(
            pdf_path,
            output_csv,
            customer_id="ICICI001",
            customer_info={
                'DOB': '01/01/1990',
                'Gender': 'M',
                'Location': 'MUMBAI'
            }
        )
        print(f"[OK] Successfully extracted {len(df_transactions)} transactions")
        print(f"[OK] Saved to: {output_csv}")
    except Exception as e:
        print(f"[ERROR] Error processing PDF: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 2: Extract Features
    print(f"\n[2/4] Extracting Financial Features")
    print("-" * 80)
    
    try:
        extractor = FeatureExtractor()
        customer_features = extractor.extract_features(df_transactions)
        
        if len(customer_features) == 0:
            print("[ERROR] No features extracted")
            return
        
        print(f"[OK] Features extracted for {len(customer_features)} customer(s)")
        
        # Display key features
        customer_dict = customer_features.iloc[0].to_dict()
        print(f"\nFinancial Summary:")
        print(f"  Customer ID: {customer_dict.get('CustomerID', 'N/A')}")
        print(f"  Avg Monthly Income: INR {customer_dict.get('AvgMonthlyIncome', 0):,.2f}")
        print(f"  Avg Monthly Expense: INR {customer_dict.get('AvgMonthlyExpense', 0):,.2f}")
        print(f"  Avg Monthly Savings: INR {customer_dict.get('AvgMonthlySavings', 0):,.2f}")
        print(f"  Expense Ratio: {customer_dict.get('AvgExpenseRatio', 0) * 100:.2f}%")
        print(f"  Avg Balance: INR {customer_dict.get('AvgBalance', 0):,.2f}")
        print(f"  Income Stability (CV): {customer_dict.get('IncomeStability', 0):.4f}")
        print(f"  Months Observed: {customer_dict.get('MonthsObserved', 0)}")
        print(f"  Total Transactions: {customer_dict.get('TotalTransactions', 0)}")
        
    except Exception as e:
        print(f"[ERROR] Error extracting features: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 3: Generate Prediction
    print(f"\n[3/4] Generating Loan Eligibility Prediction")
    print("-" * 80)
    
    try:
        labeler = LoanEligibilityLabeler()
        label, score, rule_results = labeler.generate_label(customer_dict)
        
        print(f"\nPrediction Result:")
        print(f"  Eligibility: {label}")
        print(f"  Score: {score}/10")
        
        print(f"\nRule Assessment:")
        print(f"  Income Sufficient (>=INR 20,000): {'[PASS]' if rule_results.get('income_sufficient') else '[FAIL]'} (2 points)")
        print(f"  Expense Ratio Acceptable (<=65%): {'[PASS]' if rule_results.get('expense_ratio_acceptable') else '[FAIL]'} (3 points)")
        print(f"  Savings Adequate (>=20%): {'[PASS]' if rule_results.get('savings_adequate') else '[FAIL]'} (2 points)")
        print(f"  Balance Sufficient (>=2x expenses): {'[PASS]' if rule_results.get('balance_sufficient') else '[FAIL]'} (2 points)")
        print(f"  Income Stable (CV <=0.30): {'[PASS]' if rule_results.get('income_stable') else '[FAIL]'} (1 point)")
        
    except Exception as e:
        print(f"[ERROR] Error generating prediction: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # Step 4: Detailed Explanation
    print(f"\n[4/4] Detailed Explanation")
    print("-" * 80)
    
    try:
        explanation = labeler.get_explanation(customer_dict)
        print(f"\n{explanation}")
    except Exception as e:
        print(f"[ERROR] Error generating explanation: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 80)
    print("PROCESSING COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()

