"""
Usage Example: Loan Eligibility Feature Extraction & Labeling

This script demonstrates how to use the feature extraction and labeling modules.
"""

import pandas as pd
from feature_extractor import FeatureExtractor
from loan_eligibility import LoanEligibilityLabeler


def example_usage():
    """Example of how to use the modules."""
    
    # Step 1: Load your bank transactions data
    # Replace with your actual file path
    input_file = "path/to/bank_transactions.csv"
    df_transactions = pd.read_csv(input_file)
    
    print("="*60)
    print("STEP 1: Feature Extraction")
    print("="*60)
    
    # Step 2: Extract features
    extractor = FeatureExtractor(min_salary_threshold=20000)
    customer_features = extractor.extract_features(df_transactions)
    
    print(f"\nExtracted features for {len(customer_features):,} customers")
    print("\nSample features:")
    print(customer_features[['CustomerID', 'AvgMonthlyIncome', 'AvgMonthlyExpense', 
                             'AvgExpenseRatio', 'AvgBalance']].head())
    
    # Step 3: Generate loan eligibility labels
    print("\n" + "="*60)
    print("STEP 2: Loan Eligibility Labeling")
    print("="*60)
    
    labeler = LoanEligibilityLabeler(
        min_salary=20000,
        expense_ratio_threshold=0.65,
        passing_score=7
    )
    
    df_labeled = labeler.label_customers(customer_features)
    
    # Step 4: View results
    print("\nEligibility Summary:")
    print(df_labeled['LoanEligibility'].value_counts())
    
    print("\nScore Distribution:")
    print(df_labeled['EligibilityScore'].describe())
    
    # Step 5: Get explanation for a specific customer
    print("\n" + "="*60)
    print("STEP 3: Sample Explanation")
    print("="*60)
    
    sample_customer = df_labeled.iloc[0].to_dict()
    explanation = labeler.get_explanation(sample_customer)
    print(explanation)
    
    # Step 6: Save labeled dataset
    output_file = "labeled_customers.csv"
    df_labeled.to_csv(output_file, index=False)
    print(f"\n✓ Saved labeled dataset to {output_file}")
    
    return df_labeled


if __name__ == "__main__":
    print("Loan Eligibility Feature Extraction & Labeling Example")
    print("="*60)
    print("\nNote: Update the input_file path with your actual CSV file path")
    print("="*60)
    
    # Uncomment to run:
    # df_labeled = example_usage()

