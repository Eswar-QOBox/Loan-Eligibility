"""
Loan Eligibility Labeling Module
Rule-based loan eligibility assessment based on salary vs spend logic.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
try:
    from .risk_scorer import LoanRiskScorer
except ImportError:
    from risk_scorer import LoanRiskScorer


class LoanEligibilityLabeler:
    """
    Rule-based loan eligibility labeling system.
    Uses bank-like rules to generate YES/NO labels based on financial behavior.
    """
    
    def __init__(
        self,
        min_salary: float = 20000,
        expense_ratio_threshold: float = 0.65,
        savings_ratio_threshold: float = 0.20,
        balance_multiplier: float = 2.0,
        income_stability_threshold: float = 0.30,
        passing_score: int = 7
    ):
        """
        Initialize Loan Eligibility Labeler.
        
        Args:
            min_salary: Minimum monthly income threshold (default: 20000 INR)
            expense_ratio_threshold: Maximum acceptable expense ratio (default: 0.65)
            savings_ratio_threshold: Minimum savings ratio (default: 0.20 = 20%)
            balance_multiplier: Balance should be >= this × monthly expense (default: 2.0)
            income_stability_threshold: Max coefficient of variation for income (default: 0.30)
            passing_score: Minimum score to be eligible (default: 7 out of 10)
        """
        self.min_salary = min_salary
        self.expense_ratio_threshold = expense_ratio_threshold
        self.savings_ratio_threshold = savings_ratio_threshold
        self.balance_multiplier = balance_multiplier
        self.income_stability_threshold = income_stability_threshold
        self.passing_score = passing_score
    
    def calculate_score(self, customer_features: Dict) -> Tuple[int, Dict[str, bool]]:
        """
        Calculate eligibility score based on rules.
        
        Scoring System:
        - Rule 1: Income ≥ threshold → +2 points
        - Rule 2: Expense ratio ≤ threshold → +3 points
        - Rule 3: Savings ≥ threshold → +2 points
        - Rule 4: Balance sufficient → +2 points
        - Rule 5: Stable income → +1 point
        Total: 10 points
        
        Args:
            customer_features: Dictionary with customer financial features
            
        Returns:
            Tuple of (score, rule_results_dict)
        """
        score = 0
        rule_results = {}
        
        # Extract features
        avg_income = customer_features.get('AvgMonthlyIncome', 0)
        avg_expense = customer_features.get('AvgMonthlyExpense', 0)
        avg_savings = customer_features.get('AvgMonthlySavings', 0)
        avg_balance = customer_features.get('AvgBalance', 0)
        expense_ratio = customer_features.get('AvgExpenseRatio', 1.0)
        income_stability = customer_features.get('IncomeStability', 1.0)
        
        # Rule 1: Minimum Income (2 points)
        if avg_income >= self.min_salary:
            score += 2
            rule_results['income_sufficient'] = True
        else:
            rule_results['income_sufficient'] = False
        
        # Rule 2: Expense Ratio (3 points) - MOST IMPORTANT
        if expense_ratio <= self.expense_ratio_threshold:
            score += 3
            rule_results['expense_ratio_acceptable'] = True
        else:
            rule_results['expense_ratio_acceptable'] = False
        
        # Rule 3: Savings Check (2 points)
        savings_ratio = avg_savings / avg_income if avg_income > 0 else 0
        if savings_ratio >= self.savings_ratio_threshold:
            score += 2
            rule_results['savings_adequate'] = True
        else:
            rule_results['savings_adequate'] = False
        
        # Rule 4: Balance Cushion (2 points)
        required_balance = avg_expense * self.balance_multiplier
        if avg_balance >= required_balance:
            score += 2
            rule_results['balance_sufficient'] = True
        else:
            rule_results['balance_sufficient'] = False
        
        # Rule 5: Income Stability (1 point)
        if income_stability <= self.income_stability_threshold:
            score += 1
            rule_results['income_stable'] = True
        else:
            rule_results['income_stable'] = False
        
        return score, rule_results
    
    def generate_label(self, customer_features: Dict) -> Tuple[str, int, Dict]:
        """
        Generate loan eligibility label (YES/NO) for a customer.
        
        Args:
            customer_features: Dictionary with customer financial features
            
        Returns:
            Tuple of (label, score, rule_results)
        """
        score, rule_results = self.calculate_score(customer_features)
        
        label = "YES" if score >= self.passing_score else "NO"
        
        return label, score, rule_results
    
    def generate_label_with_risk(self, customer_features: Dict) -> Tuple[str, int, Dict, Dict]:
        """
        Generate loan eligibility label with risk scoring.
        
        Args:
            customer_features: Dictionary with customer financial features
            
        Returns:
            Tuple of (label, score, rule_results, risk_assessment)
        """
        # Get basic eligibility
        label, score, rule_results = self.generate_label(customer_features)
        
        # Calculate risk score
        risk_scorer = LoanRiskScorer(
            min_salary=self.min_salary,
            expense_ratio_threshold=self.expense_ratio_threshold
        )
        risk_assessment = risk_scorer.assess_customer(customer_features)
        
        return label, score, rule_results, risk_assessment
    
    def label_customers(self, customer_features_df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate labels for all customers in the dataframe.
        
        Args:
            customer_features_df: Dataframe with customer features
            
        Returns:
            Dataframe with added eligibility labels and scores
        """
        df_labeled = customer_features_df.copy()
        
        labels = []
        scores = []
        rule_results_list = []
        
        for _, row in df_labeled.iterrows():
            customer_dict = row.to_dict()
            label, score, rule_results = self.generate_label(customer_dict)
            
            labels.append(label)
            scores.append(score)
            rule_results_list.append(rule_results)
        
        # Add columns
        df_labeled['LoanEligibility'] = labels
        df_labeled['EligibilityScore'] = scores
        
        # Expand rule results into separate columns
        rule_df = pd.DataFrame(rule_results_list)
        df_labeled = pd.concat([df_labeled, rule_df], axis=1)
        
        return df_labeled
    
    def get_explanation(self, customer_features: Dict) -> str:
        """
        Generate human-readable explanation for eligibility decision.
        
        Args:
            customer_features: Dictionary with customer financial features
            
        Returns:
            Explanation string
        """
        label, score, rule_results = self.generate_label(customer_features)
        
        avg_income = customer_features.get('AvgMonthlyIncome', 0)
        avg_expense = customer_features.get('AvgMonthlyExpense', 0)
        expense_ratio = customer_features.get('AvgExpenseRatio', 0)
        avg_savings = customer_features.get('AvgMonthlySavings', 0)
        avg_balance = customer_features.get('AvgBalance', 0)
        
        explanation = f"Loan Eligibility: {label} (Score: {score}/10)\n\n"
        explanation += f"Financial Summary:\n"
        explanation += f"- Average Monthly Income: INR {avg_income:,.2f}\n"
        explanation += f"- Average Monthly Expense: INR {avg_expense:,.2f}\n"
        explanation += f"- Expense Ratio: {expense_ratio:.2%}\n"
        explanation += f"- Average Monthly Savings: INR {avg_savings:,.2f}\n"
        explanation += f"- Average Bank Balance: INR {avg_balance:,.2f}\n\n"
        
        explanation += "Rule Assessment:\n"
        explanation += f"[OK] Income Sufficient: {rule_results.get('income_sufficient', False)}\n"
        explanation += f"[OK] Expense Ratio Acceptable: {rule_results.get('expense_ratio_acceptable', False)}\n"
        explanation += f"[OK] Savings Adequate: {rule_results.get('savings_adequate', False)}\n"
        explanation += f"[OK] Balance Sufficient: {rule_results.get('balance_sufficient', False)}\n"
        explanation += f"[OK] Income Stable: {rule_results.get('income_stable', False)}\n"
        
        return explanation

