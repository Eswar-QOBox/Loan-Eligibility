"""
Main Script: Process Bank Transactions and Generate Loan Eligibility Labels
"""

import pandas as pd
import numpy as np
import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from data_analysis.feature_extractor import FeatureExtractor
from data_analysis.loan_eligibility import LoanEligibilityLabeler


def load_data(file_path: str) -> pd.DataFrame:
    """
    Load bank transactions CSV file.
    
    Args:
        file_path: Path to CSV file
        
    Returns:
        Loaded dataframe
    """
    print(f"Loading data from {file_path}...")
    df = pd.read_csv(file_path)
    print(f"Loaded {len(df):,} transactions")
    return df


def process_and_label(
    input_file: str,
    output_file: str = None,
    min_salary: float = 20000,
    expense_ratio_threshold: float = 0.65
):
    """
    Complete pipeline: Extract features and generate loan eligibility labels.
    
    Args:
        input_file: Path to input CSV file
        output_file: Path to save labeled dataset (optional)
        min_salary: Minimum salary threshold
        expense_ratio_threshold: Expense ratio threshold
    """
    # Step 1: Load data
    df_raw = load_data(input_file)
    
    # Step 2: Extract features
    print("\n" + "="*60)
    print("STEP 1: Feature Extraction")
    print("="*60)
    
    extractor = FeatureExtractor(min_salary_threshold=min_salary)
    customer_features = extractor.extract_features(df_raw)
    
    print(f"\nExtracted features for {len(customer_features):,} customers")
    print("\nFeature Summary:")
    print(customer_features[['AvgMonthlyIncome', 'AvgMonthlyExpense', 
                             'AvgExpenseRatio', 'AvgBalance']].describe())
    
    # Step 3: Generate loan eligibility labels
    print("\n" + "="*60)
    print("STEP 2: Loan Eligibility Labeling")
    print("="*60)
    
    labeler = LoanEligibilityLabeler(
        min_salary=min_salary,
        expense_ratio_threshold=expense_ratio_threshold
    )
    
    df_labeled = labeler.label_customers(customer_features)
    
    # Step 4: Summary statistics
    print("\n" + "="*60)
    print("STEP 3: Results Summary")
    print("="*60)
    
    eligible_count = (df_labeled['LoanEligibility'] == 'YES').sum()
    total_count = len(df_labeled)
    eligibility_rate = (eligible_count / total_count) * 100
    
    print(f"\nTotal Customers: {total_count:,}")
    print(f"Eligible (YES): {eligible_count:,} ({eligibility_rate:.2f}%)")
    print(f"Not Eligible (NO): {total_count - eligible_count:,} ({100 - eligibility_rate:.2f}%)")
    
    print("\nScore Distribution:")
    print(df_labeled['EligibilityScore'].describe())
    
    print("\nEligibility by Score:")
    score_dist = df_labeled.groupby('EligibilityScore')['LoanEligibility'].value_counts().unstack(fill_value=0)
    print(score_dist)
    
    # Step 5: Save results
    if output_file:
        print(f"\nSaving labeled dataset to {output_file}...")
        df_labeled.to_csv(output_file, index=False)
        print("SUCCESS: Saved successfully!")
    
    # Step 6: Sample explanations
    print("\n" + "="*60)
    print("STEP 4: Sample Explanations")
    print("="*60)
    
    # Show a few examples
    sample_yes = df_labeled[df_labeled['LoanEligibility'] == 'YES'].head(2)
    sample_no = df_labeled[df_labeled['LoanEligibility'] == 'NO'].head(2)
    
    print("\n--- Example: ELIGIBLE Customer ---")
    if len(sample_yes) > 0:
        sample_customer = sample_yes.iloc[0].to_dict()
        explanation = labeler.get_explanation(sample_customer)
        print(explanation)
    
    print("\n--- Example: NOT ELIGIBLE Customer ---")
    if len(sample_no) > 0:
        sample_customer = sample_no.iloc[0].to_dict()
        explanation = labeler.get_explanation(sample_customer)
        print(explanation)
    
    return df_labeled


def main():
    """Main execution function."""
    # Configuration
    INPUT_FILE = r"c:\Users\rcbes\AppData\Local\Temp\cf115141-8635-4863-a799-93e07b676e48_bank_transactions.zip.e48\bank_transactions.csv"
    OUTPUT_FILE = "flask backend/data_analysis/labeled_customers.csv"
    
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    # Process and label
    df_labeled = process_and_label(
        input_file=INPUT_FILE,
        output_file=OUTPUT_FILE,
        min_salary=20000,
        expense_ratio_threshold=0.65
    )
    
    print("\n" + "="*60)
    print("✓ Processing Complete!")
    print("="*60)
    print(f"\nLabeled dataset saved to: {OUTPUT_FILE}")
    print(f"Ready for ML model training!")


if __name__ == "__main__":
    main()

