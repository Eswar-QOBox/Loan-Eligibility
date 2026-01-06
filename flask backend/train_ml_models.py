"""
Script to train ML models on labeled loan data
Run this after generating labeled data from process_loan_data.py
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from data_analysis.ml_trainer import train_ml_models
from data_analysis.process_loan_data import process_and_label

def main():
    """
    Complete pipeline: Generate labels and train ML models
    """
    print("="*80)
    print("ML TRAINING PIPELINE")
    print("="*80)
    
    # Step 1: Generate labeled data (if not exists)
    labeled_data_path = "results/labeled_customers.csv"
    input_data_path = "data/bank_transactions.csv"
    
    if not Path(labeled_data_path).exists():
        print("\n[STEP 1] Generating labeled data from transactions...")
        print(f"Input: {input_data_path}")
        print(f"Output: {labeled_data_path}")
        
        if not Path(input_data_path).exists():
            print(f"\nERROR: Input file not found: {input_data_path}")
            print("Please provide path to bank_transactions.csv")
            print("\nUsage:")
            print("  python train_ml_models.py <path_to_bank_transactions.csv>")
            return
        
        # Create results directory
        Path("results").mkdir(exist_ok=True)
        
        # Process and label
        process_and_label(
            input_file=input_data_path,
            output_file=labeled_data_path,
            min_salary=20000,
            expense_ratio_threshold=0.65
        )
    else:
        print(f"\n[STEP 1] Using existing labeled data: {labeled_data_path}")
    
    # Step 2: Train ML models
    print("\n" + "="*80)
    print("[STEP 2] Training ML Models")
    print("="*80)
    
    results = train_ml_models(
        labeled_data_path=labeled_data_path,
        models_dir="models",
        test_size=0.2
    )
    
    # Step 3: Summary
    print("\n" + "="*80)
    print("TRAINING COMPLETE")
    print("="*80)
    print("\nModel Performance Summary:")
    for model_name, metrics in results.items():
        print(f"\n{model_name.upper()}:")
        print(f"  Accuracy: {metrics['accuracy']:.4f}")
        print(f"  F1 Score: {metrics['f1_score']:.4f}")
        print(f"  ROC AUC: {metrics['roc_auc']:.4f}")
    
    print("\n✓ Models saved to models/ directory")
    print("✓ Ready for production use!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Custom input file provided
        input_file = sys.argv[1]
        labeled_data_path = "results/labeled_customers.csv"
        
        from data_analysis.process_loan_data import process_and_label
        Path("results").mkdir(exist_ok=True)
        
        process_and_label(
            input_file=input_file,
            output_file=labeled_data_path,
            min_salary=20000,
            expense_ratio_threshold=0.65
        )
        
        train_ml_models(labeled_data_path, models_dir="models")
    else:
        main()

