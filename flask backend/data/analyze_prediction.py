"""
Detailed Analysis of ICICI Loan Prediction Results
"""

import pandas as pd
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data_analysis.loan_eligibility import LoanEligibilityLabeler

def analyze_prediction():
    """Analyze and explain the loan prediction results"""
    
    # Load prediction results
    pred_file = Path(__file__).parent / "ICICI_loan_prediction.csv"
    trans_file = Path(__file__).parent / "ICICI_Salary_Account_1_yr_Statement_transactions.csv"
    
    print("=" * 80)
    print("ICICI LOAN ELIGIBILITY PREDICTION ANALYSIS")
    print("=" * 80)
    
    # Load prediction data
    df_pred = pd.read_csv(pred_file)
    df_trans = pd.read_csv(trans_file)
    
    customer = df_pred.iloc[0]
    
    print("\n" + "=" * 80)
    print("CUSTOMER INFORMATION")
    print("=" * 80)
    print(f"Customer ID: {customer['CustomerID']}")
    print(f"Gender: {customer['CustGender']}")
    print(f"Location: {customer['CustLocation']}")
    print(f"Total Transactions: {customer['TotalTransactions']}")
    print(f"Months Observed: {customer['MonthsObserved']}")
    
    print("\n" + "=" * 80)
    print("FINANCIAL METRICS")
    print("=" * 80)
    
    # Note: Values are negative which suggests deposits/withdrawals might be reversed
    # But let's analyze based on absolute values
    avg_income = abs(customer['AvgMonthlyIncome'])
    avg_expense = abs(customer['AvgMonthlyExpense'])
    avg_savings = customer['AvgMonthlySavings']
    avg_balance = customer['AvgBalance']
    expense_ratio = customer['AvgExpenseRatio']
    income_stability = customer['IncomeStability']
    
    print(f"\nAverage Monthly Income: INR {avg_income:,.2f}")
    print(f"Average Monthly Expense: INR {avg_expense:,.2f}")
    print(f"Average Monthly Savings: INR {avg_savings:,.2f}")
    print(f"Average Account Balance: INR {avg_balance:,.2f}")
    print(f"Expense Ratio: {expense_ratio:.2%}")
    print(f"Income Stability (CV): {income_stability:.4f}")
    print(f"  (Lower is better, <0.30 indicates stable income)")
    
    print("\n" + "=" * 80)
    print("ELIGIBILITY ASSESSMENT")
    print("=" * 80)
    
    eligibility = customer['LoanEligibility']
    score = int(customer['EligibilityScore'])
    passing_score = 7
    
    print(f"\nFinal Decision: {eligibility}")
    print(f"Eligibility Score: {score}/10")
    print(f"Required Score: {passing_score}/10")
    print(f"Status: {'ELIGIBLE' if eligibility == 'YES' else 'NOT ELIGIBLE'}")
    
    print("\n" + "=" * 80)
    print("RULE-BY-RULE BREAKDOWN")
    print("=" * 80)
    
    # Get rule results
    rules = {
        'Income Sufficient': (customer['income_sufficient'], 2, 'Monthly income >= INR 20,000'),
        'Expense Ratio Acceptable': (customer['expense_ratio_acceptable'], 3, 'Expense ratio <= 65%'),
        'Savings Adequate': (customer['savings_adequate'], 2, 'Savings >= 20% of income'),
        'Balance Sufficient': (customer['balance_sufficient'], 2, 'Balance >= 2x monthly expense'),
        'Income Stable': (customer['income_stable'], 1, 'Income variation (CV) <= 0.30')
    }
    
    earned_points = 0
    for rule_name, (passed, points, criteria) in rules.items():
        status = "PASS" if passed else "FAIL"
        symbol = "[OK]" if passed else "[X]"
        earned = points if passed else 0
        earned_points += earned
        
        print(f"\n{symbol} {rule_name} ({points} points)")
        print(f"   Criteria: {criteria}")
        print(f"   Status: {status}")
        if passed:
            print(f"   Points Earned: {earned}/{points}")
        else:
            print(f"   Points Earned: {earned}/{points}")
            # Explain why it failed
            if rule_name == 'Income Sufficient':
                print(f"   Reason: Average income (INR {avg_income:,.2f}) is below threshold (INR 20,000)")
            elif rule_name == 'Expense Ratio Acceptable':
                print(f"   Reason: Expense ratio ({expense_ratio:.2%}) exceeds threshold (65%)")
            elif rule_name == 'Savings Adequate':
                savings_ratio = avg_savings / avg_income if avg_income > 0 else 0
                print(f"   Reason: Savings ratio ({savings_ratio:.2%}) is below threshold (20%)")
            elif rule_name == 'Balance Sufficient':
                required_balance = avg_expense * 2
                print(f"   Reason: Balance (INR {avg_balance:,.2f}) is below required (INR {required_balance:,.2f})")
            elif rule_name == 'Income Stable':
                print(f"   Reason: Income stability ({income_stability:.4f}) exceeds threshold (0.30)")
    
    print(f"\nTotal Points: {earned_points}/10")
    
    print("\n" + "=" * 80)
    print("DETAILED EXPLANATION")
    print("=" * 80)
    
    print(f"\nThe customer has been assessed as {eligibility} for a loan.")
    print(f"\nKey Findings:")
    
    # Income analysis
    if not customer['income_sufficient']:
        print(f"\n1. INCOME INSUFFICIENT:")
        print(f"   - Average monthly income: INR {avg_income:,.2f}")
        print(f"   - Required minimum: INR 20,000")
        print(f"   - Shortfall: INR {20000 - avg_income:,.2f}")
        print(f"   - This is a critical factor as it indicates low earning capacity.")
    
    # Expense ratio analysis
    if customer['expense_ratio_acceptable']:
        print(f"\n2. EXPENSE MANAGEMENT: GOOD")
        print(f"   - Expense ratio: {expense_ratio:.2%}")
        print(f"   - This indicates good financial discipline.")
    else:
        print(f"\n2. EXPENSE MANAGEMENT: NEEDS IMPROVEMENT")
        print(f"   - Expense ratio: {expense_ratio:.2%}")
        print(f"   - This means expenses are too high relative to income.")
    
    # Savings analysis
    if not customer['savings_adequate']:
        savings_ratio = avg_savings / avg_income if avg_income > 0 else 0
        print(f"\n3. SAVINGS INADEQUATE:")
        print(f"   - Savings ratio: {savings_ratio:.2%}")
        print(f"   - Required: 20% of income")
        print(f"   - This indicates inability to save for emergencies.")
    
    # Balance analysis
    if customer['balance_sufficient']:
        print(f"\n4. ACCOUNT BALANCE: SUFFICIENT")
        print(f"   - Average balance: INR {avg_balance:,.2f}")
        print(f"   - This provides a safety buffer.")
    else:
        required_balance = avg_expense * 2
        print(f"\n4. ACCOUNT BALANCE: INSUFFICIENT")
        print(f"   - Average balance: INR {avg_balance:,.2f}")
        print(f"   - Required: INR {required_balance:,.2f}")
    
    # Income stability
    if customer['income_stable']:
        print(f"\n5. INCOME STABILITY: STABLE")
        print(f"   - Coefficient of variation: {income_stability:.4f}")
        print(f"   - This indicates consistent income flow.")
    else:
        print(f"\n5. INCOME STABILITY: UNSTABLE")
        print(f"   - Coefficient of variation: {income_stability:.4f}")
        print(f"   - High variation indicates irregular income.")
    
    print("\n" + "=" * 80)
    print("RECOMMENDATIONS")
    print("=" * 80)
    
    recommendations = []
    
    if not customer['income_sufficient']:
        recommendations.append("Increase monthly income to at least INR 20,000")
    
    if not customer['expense_ratio_acceptable']:
        recommendations.append("Reduce monthly expenses to bring expense ratio below 65%")
    
    if not customer['savings_adequate']:
        recommendations.append("Increase savings rate to at least 20% of monthly income")
    
    if not customer['balance_sufficient']:
        recommendations.append("Maintain account balance at least 2x monthly expenses")
    
    if not customer['income_stable']:
        recommendations.append("Work towards more stable and consistent income")
    
    if recommendations:
        print("\nTo improve loan eligibility:")
        for i, rec in enumerate(recommendations, 1):
            print(f"{i}. {rec}")
    else:
        print("\nAll criteria are met! Customer is eligible for loan.")
    
    print("\n" + "=" * 80)
    print("TRANSACTION SUMMARY")
    print("=" * 80)
    
    # Analyze transaction patterns
    df_trans['TransactionAmount (INR)'] = pd.to_numeric(df_trans['TransactionAmount (INR)'])
    
    total_credits = df_trans[df_trans['TransactionAmount (INR)'] > 0]['TransactionAmount (INR)'].sum()
    total_debits = abs(df_trans[df_trans['TransactionAmount (INR)'] < 0]['TransactionAmount (INR)'].sum())
    
    print(f"\nTotal Credits (Deposits): INR {total_credits:,.2f}")
    print(f"Total Debits (Withdrawals): INR {total_debits:,.2f}")
    print(f"Net Flow: INR {total_credits - total_debits:,.2f}")
    print(f"Average Transaction Size: INR {df_trans['TransactionAmount (INR)'].abs().mean():,.2f}")
    
    print("\n" + "=" * 80)

if __name__ == "__main__":
    analyze_prediction()

