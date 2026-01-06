"""
Rule-Based Loan Risk Scoring System (0-100)
Bank-style risk assessment for loan eligibility
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Optional


class LoanRiskScorer:
    """
    Rule-based loan risk scoring system.
    Computes risk score (0-100) where:
    - 0 = Extremely Safe
    - 100 = Extremely Risky
    """
    
    def __init__(
        self,
        min_salary: float = 20000,
        foir_threshold: float = 0.40,
        expense_ratio_threshold: float = 0.75,
        salary_consistency_threshold: float = 0.70,
        max_negative_balance_days: int = 5
    ):
        """
        Initialize Risk Scorer.
        
        Args:
            min_salary: Minimum monthly income threshold
            foir_threshold: Maximum FOIR (Fixed Obligation to Income Ratio)
            expense_ratio_threshold: Maximum expense ratio
            salary_consistency_threshold: Minimum salary consistency ratio
            max_negative_balance_days: Maximum allowed negative balance days
        """
        self.min_salary = min_salary
        self.foir_threshold = foir_threshold
        self.expense_ratio_threshold = expense_ratio_threshold
        self.salary_consistency_threshold = salary_consistency_threshold
        self.max_negative_balance_days = max_negative_balance_days
    
    def calculate_surplus_risk(self, surplus_ratio: float) -> float:
        """
        Calculate surplus ratio risk (0-30 points).
        
        Args:
            surplus_ratio: Monthly surplus / Monthly income
            
        Returns:
            Risk score (0-30)
        """
        if surplus_ratio >= 0.4:
            return 0
        elif surplus_ratio >= 0.3:
            return 10
        elif surplus_ratio >= 0.2:
            return 20
        else:
            return 30
    
    def calculate_foir_risk(self, foir: float) -> float:
        """
        Calculate FOIR risk (0-25 points).
        
        Args:
            foir: Fixed Obligation to Income Ratio (existing_EMI / income)
            
        Returns:
            Risk score (0-25)
        """
        if foir <= 0.30:
            return 0
        elif foir <= 0.40:
            return 10
        elif foir <= 0.50:
            return 20
        else:
            return 25
    
    def calculate_expense_risk(self, expense_ratio: float) -> float:
        """
        Calculate expense ratio risk (0-20 points).
        
        Args:
            expense_ratio: Monthly expense / Monthly income
            
        Returns:
            Risk score (0-20)
        """
        if expense_ratio <= 0.60:
            return 0
        elif expense_ratio <= 0.75:
            return 10
        elif expense_ratio <= 0.85:
            return 15
        else:
            return 20
    
    def calculate_salary_stability_risk(self, salary_consistency: float) -> float:
        """
        Calculate salary stability risk (0-15 points).
        
        Args:
            salary_consistency: months_with_salary / total_months
            
        Returns:
            Risk score (0-15)
        """
        if salary_consistency >= 0.9:
            return 0
        elif salary_consistency >= 0.7:
            return 5
        elif salary_consistency >= 0.5:
            return 10
        else:
            return 15
    
    def calculate_banking_discipline_risk(
        self,
        negative_balance_days: int = 0,
        emi_bounce_count: int = 0
    ) -> float:
        """
        Calculate banking discipline risk (0-10 points, with EMI bounce penalty).
        
        Args:
            negative_balance_days: Number of days with negative balance
            emi_bounce_count: Number of EMI bounces
            
        Returns:
            Risk score (0-20, can exceed 10 if EMI bounce)
        """
        risk = 0
        
        # Negative balance risk
        if negative_balance_days == 0:
            risk += 0
        elif negative_balance_days <= 5:
            risk += 5
        else:
            risk += 10
        
        # EMI bounce is a HARD PENALTY (adds +10)
        if emi_bounce_count > 0:
            risk += 10
        
        return min(risk, 20)  # Cap at 20 for discipline risk
    
    def calculate_risk_score(self, customer_features: Dict) -> Tuple[float, Dict]:
        """
        Calculate total risk score (0-100) for a customer.
        
        Args:
            customer_features: Dictionary with customer financial features
            
        Returns:
            Tuple of (risk_score, risk_breakdown_dict)
        """
        # Extract features
        avg_income = customer_features.get('AvgMonthlyIncome', 0)
        avg_expense = customer_features.get('AvgMonthlyExpense', 0)
        avg_savings = customer_features.get('AvgMonthlySavings', 0)
        expense_ratio = customer_features.get('AvgExpenseRatio', 1.0)
        
        # Calculate surplus ratio
        surplus_ratio = avg_savings / avg_income if avg_income > 0 else 0
        
        # FOIR (Fixed Obligation to Income Ratio)
        # For now, we'll estimate existing EMI from transaction patterns
        # In production, this would come from credit bureau data
        existing_emi = customer_features.get('ExistingEMI', 0)  # Default to 0 if not available
        foir = existing_emi / avg_income if avg_income > 0 else 0
        
        # Salary consistency (months with salary / total months)
        salary_consistency = customer_features.get('SalaryConsistency', 1.0)
        
        # Banking discipline
        negative_balance_days = customer_features.get('NegativeBalanceDays', 0)
        emi_bounce_count = customer_features.get('EMIBounceCount', 0)
        
        # Calculate individual risk components
        surplus_risk = self.calculate_surplus_risk(surplus_ratio)
        foir_risk = self.calculate_foir_risk(foir)
        expense_risk = self.calculate_expense_risk(expense_ratio)
        salary_risk = self.calculate_salary_stability_risk(salary_consistency)
        discipline_risk = self.calculate_banking_discipline_risk(
            negative_balance_days,
            emi_bounce_count
        )
        
        # Total risk score
        total_risk = surplus_risk + foir_risk + expense_risk + salary_risk + discipline_risk
        
        # Risk breakdown
        risk_breakdown = {
            'surplus_risk': surplus_risk,
            'foir_risk': foir_risk,
            'expense_risk': expense_risk,
            'salary_risk': salary_risk,
            'discipline_risk': discipline_risk,
            'total_risk': total_risk,
            'surplus_ratio': surplus_ratio,
            'foir': foir,
            'expense_ratio': expense_ratio,
            'salary_consistency': salary_consistency,
            'negative_balance_days': negative_balance_days,
            'emi_bounce_count': emi_bounce_count
        }
        
        return min(total_risk, 100), risk_breakdown  # Cap at 100
    
    def get_decision(self, risk_score: float) -> Tuple[str, str, Dict]:
        """
        Get loan decision based on risk score.
        
        Args:
            risk_score: Risk score (0-100)
            
        Returns:
            Tuple of (decision, interest_range, decision_details)
        """
        if risk_score <= 20:
            decision = "Auto-Approve"
            interest_range = "10-12%"
            risk_level = "Excellent"
        elif risk_score <= 40:
            decision = "Approve"
            interest_range = "13-15%"
            risk_level = "Good"
        elif risk_score <= 60:
            decision = "Borderline"
            interest_range = "16-18%"
            risk_level = "Moderate"
        elif risk_score <= 75:
            decision = "High Risk"
            interest_range = "Manual Review"
            risk_level = "High"
        else:
            decision = "Reject"
            interest_range = "N/A"
            risk_level = "Very High"
        
        decision_details = {
            'decision': decision,
            'interest_range': interest_range,
            'risk_level': risk_level,
            'risk_score': risk_score
        }
        
        return decision, interest_range, decision_details
    
    def calculate_max_affordable_emi(self, monthly_surplus: float) -> float:
        """
        Calculate maximum affordable EMI (50% of surplus for safety margin).
        
        Args:
            monthly_surplus: Monthly income - Monthly expense
            
        Returns:
            Maximum affordable EMI
        """
        return monthly_surplus * 0.5
    
    def calculate_loan_amount(
        self,
        max_affordable_emi: float,
        tenure_months: int = 60,
        income: float = 0
    ) -> float:
        """
        Calculate maximum loan amount.
        
        Args:
            max_affordable_emi: Maximum affordable EMI
            tenure_months: Loan tenure in months (default: 60)
            income: Monthly income (for income-based cap)
            
        Returns:
            Maximum loan amount
        """
        # EMI-based calculation
        emi_based_amount = max_affordable_emi * tenure_months
        
        # Income-based cap (15x monthly income)
        income_based_cap = income * 15
        
        # Return minimum of both
        return min(emi_based_amount, income_based_cap)
    
    def assess_customer(self, customer_features: Dict) -> Dict:
        """
        Complete risk assessment for a customer.
        
        Args:
            customer_features: Dictionary with customer financial features
            
        Returns:
            Complete assessment dictionary
        """
        # Calculate risk score
        risk_score, risk_breakdown = self.calculate_risk_score(customer_features)
        
        # Get decision
        decision, interest_range, decision_details = self.get_decision(risk_score)
        
        # Calculate loan affordability
        avg_income = customer_features.get('AvgMonthlyIncome', 0)
        avg_savings = customer_features.get('AvgMonthlySavings', 0)
        max_affordable_emi = self.calculate_max_affordable_emi(avg_savings)
        max_loan_amount = self.calculate_loan_amount(max_affordable_emi, 60, avg_income)
        
        # Compile assessment
        assessment = {
            'risk_score': risk_score,
            'decision': decision,
            'interest_range': interest_range,
            'risk_level': decision_details['risk_level'],
            'max_affordable_emi': max_affordable_emi,
            'max_loan_amount': max_loan_amount,
            'risk_breakdown': risk_breakdown,
            'eligibility': 'YES' if decision in ['Auto-Approve', 'Approve', 'Borderline'] else 'NO'
        }
        
        return assessment

