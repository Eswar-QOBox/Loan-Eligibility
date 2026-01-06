"""Test Risk Scoring System"""
from data_analysis.risk_scorer import LoanRiskScorer
from data_analysis.feature_extractor import FeatureExtractor
import pandas as pd

# Load test data
df = pd.read_csv('data/ICICI_Salary_Account_1_yr_Statement_transactions.csv')

# Extract features
extractor = FeatureExtractor()
features = extractor.extract_features(df)
customer = features.iloc[0].to_dict()

# Calculate risk assessment
scorer = LoanRiskScorer()
assessment = scorer.assess_customer(customer)

print('=== RISK ASSESSMENT TEST ===')
print(f'Risk Score: {assessment["risk_score"]}/100')
print(f'Decision: {assessment["decision"]}')
print(f'Risk Level: {assessment["risk_level"]}')
print(f'Interest Range: {assessment["interest_range"]}')
print(f'Max Affordable EMI: INR {assessment["max_affordable_emi"]:,.2f}')
print(f'Max Loan Amount: INR {assessment["max_loan_amount"]:,.2f}')
print(f'\nRisk Breakdown:')
rb = assessment['risk_breakdown']
print(f'  Surplus Risk: {rb["surplus_risk"]}')
print(f'  FOIR Risk: {rb["foir_risk"]}')
print(f'  Expense Risk: {rb["expense_risk"]}')
print(f'  Salary Risk: {rb["salary_risk"]}')
print(f'  Discipline Risk: {rb["discipline_risk"]}')

