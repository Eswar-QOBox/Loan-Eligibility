"""
Feature Extraction Module
Extracts financial metrics from bank transaction data for loan eligibility assessment.
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional


class FeatureExtractor:
    """Extracts monthly financial aggregates from bank transaction data."""
    
    def __init__(self, min_salary_threshold: float = 20000):
        """
        Initialize Feature Extractor.
        
        Args:
            min_salary_threshold: Minimum monthly income threshold (default: 20000 INR)
        """
        self.min_salary_threshold = min_salary_threshold
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess bank transaction data.
        
        Args:
            df: Raw transaction dataframe
            
        Returns:
            Cleaned dataframe
        """
        df_clean = df.copy()
        
        # Normalize column names (strip whitespace, handle case)
        df_clean.columns = df_clean.columns.str.strip()
        
        # Check if TransactionDate column exists (try different variations)
        date_col = None
        for col in df_clean.columns:
            if 'transactiondate' in col.lower() or 'transaction_date' in col.lower():
                date_col = col
                break
        
        if date_col is None:
            available_cols = ', '.join(df_clean.columns.tolist())
            raise ValueError(
                f"'TransactionDate' column not found in CSV file. "
                f"Available columns: {available_cols}. "
                f"Please check the file format."
            )
        
        # Rename to standard name if needed
        if date_col != 'TransactionDate':
            df_clean = df_clean.rename(columns={date_col: 'TransactionDate'})
        
        # Parse dates - try multiple formats
        try:
            df_clean['TransactionDate'] = pd.to_datetime(
                df_clean['TransactionDate'], 
                format='%d/%m/%y', 
                errors='coerce'
            )
        except:
            # Try alternative format
            try:
                df_clean['TransactionDate'] = pd.to_datetime(
                    df_clean['TransactionDate'], 
                    format='%m/%d/%y', 
                    errors='coerce'
                )
            except:
                # Try without format (auto-detect)
                df_clean['TransactionDate'] = pd.to_datetime(
                    df_clean['TransactionDate'], 
                    errors='coerce'
                )
        
        # Handle missing dates
        initial_count = len(df_clean)
        df_clean = df_clean.dropna(subset=['TransactionDate'])
        
        if len(df_clean) == 0:
            raise ValueError(f"All {initial_count} rows had invalid dates. Please check the date format in your CSV file.")
        
        # Parse transaction amount (remove any non-numeric characters)
        if 'TransactionAmount (INR)' not in df_clean.columns:
            raise ValueError("'TransactionAmount (INR)' column not found in CSV file.")
        
        df_clean['TransactionAmount (INR)'] = pd.to_numeric(
            df_clean['TransactionAmount (INR)'], 
            errors='coerce'
        )
        
        # Remove rows with missing or invalid amounts
        df_clean = df_clean.dropna(subset=['TransactionAmount (INR)'])
        
        if len(df_clean) == 0:
            raise ValueError("All rows had invalid transaction amounts. Please check the data.")
        
        # Handle missing account balance (fill with 0 or forward fill)
        if 'CustAccountBalance' in df_clean.columns:
            df_clean['CustAccountBalance'] = pd.to_numeric(
                df_clean['CustAccountBalance'], 
                errors='coerce'
            )
            df_clean['CustAccountBalance'] = df_clean['CustAccountBalance'].fillna(0)
        else:
            df_clean['CustAccountBalance'] = 0
        
        # Add month-year column for aggregation
        df_clean['YearMonth'] = df_clean['TransactionDate'].dt.to_period('M')
        
        # Calculate age from DOB (handle invalid dates like 1/1/1800)
        if 'CustomerDOB' in df_clean.columns:
            try:
                df_clean['CustomerDOB'] = pd.to_datetime(
                    df_clean['CustomerDOB'], 
                    format='%d/%m/%y', 
                    errors='coerce'
                )
                df_clean['Age'] = (datetime.now() - df_clean['CustomerDOB']).dt.days / 365.25
                df_clean['Age'] = df_clean['Age'].clip(lower=18, upper=100)  # Reasonable age bounds
            except Exception as e:
                # Default age if DOB parsing fails
                df_clean['Age'] = 35
        else:
            # Default age if DOB column missing
            df_clean['Age'] = 35
        
        # Classify transactions as credit (income) or debit (expense)
        # TransactionAmount (INR) format: positive = credit/deposit, negative = debit/withdrawal
        # This is already set correctly by the PDF converter (deposits - withdrawals)
        
        # Sort by customer and date for proper processing
        df_clean = df_clean.sort_values(['CustomerID', 'TransactionDate', 'TransactionTime'])
        
        # Direct classification based on TransactionAmount sign
        # Positive amounts = credits (deposits/income)
        # Negative amounts = debits (withdrawals/expenses)
        df_clean['IsCredit'] = df_clean['TransactionAmount (INR)'] > 0
        
        # Extract credit and debit amounts
        # Credits: positive TransactionAmount values
        df_clean['CreditAmount'] = df_clean['TransactionAmount (INR)'].where(
            df_clean['IsCredit'], 0
        )
        # Debits: negative TransactionAmount values (convert to positive for expense calculation)
        df_clean['DebitAmount'] = df_clean['TransactionAmount (INR)'].where(
            ~df_clean['IsCredit'], 0
        ).abs()  # Convert negative to positive for expense calculation
        
        return df_clean
    
    def identify_salary_transactions(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Identify salary transactions using heuristics.
        
        Strategy:
        1. Group by customer and month
        2. Find the largest credit transaction per month (likely salary)
        3. Mark recurring large credits as salary
        
        Args:
            df: Cleaned transaction dataframe
            
        Returns:
            Dataframe with salary flags
        """
        df_salary = df.copy()
        
        # Handle edge case: if no credits, return with IsSalary = False
        if len(df_salary[df_salary['IsCredit']]) == 0:
            df_salary['IsSalary'] = False
            df_salary['MaxCredit'] = 0
            return df_salary
        
        # Group by customer and month, find largest credit per month
        monthly_credits = df_salary[df_salary['IsCredit']].groupby(
            ['CustomerID', 'YearMonth']
        )['CreditAmount'].max().reset_index()
        monthly_credits.columns = ['CustomerID', 'YearMonth', 'MaxCredit']
        
        # Merge back to identify salary transactions
        df_salary = df_salary.merge(
            monthly_credits, 
            on=['CustomerID', 'YearMonth'], 
            how='left'
        )
        
        # Fill NaN MaxCredit with 0 (for non-credit transactions)
        df_salary['MaxCredit'] = df_salary['MaxCredit'].fillna(0)
        
        # Mark as salary if credit amount is close to max credit (within 10%)
        # For single transactions, if it's a large credit, mark as salary
        df_salary['IsSalary'] = (
            df_salary['IsCredit'] & 
            (df_salary['CreditAmount'] >= df_salary['MaxCredit'] * 0.9) &
            (df_salary['CreditAmount'] >= self.min_salary_threshold * 0.8)
        )
        
        return df_salary
    
    def compute_monthly_aggregates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute monthly financial aggregates per customer.
        
        Args:
            df: Dataframe with salary flags
            
        Returns:
            Monthly aggregates per customer
        """
        # Handle empty dataframe
        if len(df) == 0:
            return pd.DataFrame(columns=[
                'CustomerID', 'YearMonth', 'MonthlyIncome', 'MonthlyExpense',
                'AvgBalance', 'TransactionCount', 'SalaryTransactionCount',
                'SalaryAmount', 'MonthlySavings', 'ExpenseRatio', 'SavingsRatio'
            ])
        
        # First, calculate salary amount separately (if any salary transactions exist)
        if len(df[df['IsSalary']]) > 0:
            salary_amounts = df[df['IsSalary']].groupby(
                ['CustomerID', 'YearMonth']
            )['CreditAmount'].sum().reset_index()
            salary_amounts.columns = ['CustomerID', 'YearMonth', 'SalaryAmount']
        else:
            salary_amounts = pd.DataFrame(columns=['CustomerID', 'YearMonth', 'SalaryAmount'])
        
        # Group by customer and month for other aggregates
        monthly_agg = df.groupby(['CustomerID', 'YearMonth']).agg({
            'CreditAmount': 'sum',  # Total credits (income)
            'DebitAmount': 'sum',   # Total debits (expenses)
            'CustAccountBalance': 'mean',  # Average balance
            'TransactionID': 'count',  # Transaction count
            'IsSalary': 'sum',  # Number of salary transactions
        }).reset_index()
        
        # Rename columns for clarity
        monthly_agg.columns = [
            'CustomerID', 'YearMonth', 
            'MonthlyIncome', 'MonthlyExpense', 
            'AvgBalance', 'TransactionCount', 
            'SalaryTransactionCount'
        ]
        
        # Merge salary amounts (if any exist)
        if len(salary_amounts) > 0:
            monthly_agg = monthly_agg.merge(
                salary_amounts, 
                on=['CustomerID', 'YearMonth'], 
                how='left'
            )
        else:
            monthly_agg['SalaryAmount'] = 0
        
        monthly_agg['SalaryAmount'] = monthly_agg['SalaryAmount'].fillna(0)
        
        # Use salary amount if available, otherwise use total credits as income proxy
        monthly_agg['MonthlyIncome'] = monthly_agg.apply(
            lambda row: row['SalaryAmount'] if row['SalaryAmount'] > 0 
            else row['MonthlyIncome'], 
            axis=1
        )
        
        # Calculate derived metrics (handle division by zero)
        monthly_agg['MonthlySavings'] = monthly_agg['MonthlyIncome'] - monthly_agg['MonthlyExpense']
        monthly_agg['ExpenseRatio'] = monthly_agg.apply(
            lambda row: row['MonthlyExpense'] / row['MonthlyIncome'] if row['MonthlyIncome'] > 0 else 0,
            axis=1
        )
        monthly_agg['SavingsRatio'] = monthly_agg.apply(
            lambda row: row['MonthlySavings'] / row['MonthlyIncome'] if row['MonthlyIncome'] > 0 else 0,
            axis=1
        )
        
        return monthly_agg
    
    def compute_customer_features(self, monthly_agg: pd.DataFrame, 
                                  customer_info: pd.DataFrame,
                                  df_salary: pd.DataFrame = None) -> pd.DataFrame:
        """
        Compute customer-level features from monthly aggregates.
        
        Args:
            monthly_agg: Monthly aggregates dataframe
            customer_info: Customer demographic info
            
        Returns:
            Customer-level features
        """
        # Aggregate across all months for each customer
        customer_features = monthly_agg.groupby('CustomerID').agg({
            'MonthlyIncome': ['mean', 'std', 'min', 'max'],
            'MonthlyExpense': ['mean', 'std'],
            'MonthlySavings': 'mean',
            'ExpenseRatio': 'mean',
            'AvgBalance': 'mean',
            'TransactionCount': 'sum',
            'YearMonth': 'count'  # Number of months observed
        }).reset_index()
        
        # Flatten column names
        customer_features.columns = [
            'CustomerID',
            'AvgMonthlyIncome', 'IncomeStd', 'MinIncome', 'MaxIncome',
            'AvgMonthlyExpense', 'ExpenseStd',
            'AvgMonthlySavings',
            'AvgExpenseRatio',
            'AvgBalance',
            'TotalTransactions',
            'MonthsObserved'
        ]
        
        # Calculate income stability (coefficient of variation)
        customer_features['IncomeStability'] = (
            customer_features['IncomeStd'] / customer_features['AvgMonthlyIncome'].replace(0, np.nan)
        )
        
        # Calculate salary consistency (months with salary / total months)
        salary_months = monthly_agg.groupby('CustomerID').agg({
            'SalaryTransactionCount': lambda x: (x > 0).sum()  # Months with salary
        }).reset_index()
        salary_months.columns = ['CustomerID', 'MonthsWithSalary']
        customer_features = customer_features.merge(salary_months, on='CustomerID', how='left')
        customer_features['SalaryConsistency'] = (
            customer_features['MonthsWithSalary'] / customer_features['MonthsObserved']
        ).fillna(0)
        
        # Calculate negative balance days (from raw transactions)
        if df_salary is not None and 'CustAccountBalance' in df_salary.columns:
            negative_balance = df_salary.groupby('CustomerID').agg({
                'CustAccountBalance': lambda x: (x < 0).sum()  # Days with negative balance
            }).reset_index()
            negative_balance.columns = ['CustomerID', 'NegativeBalanceDays']
            customer_features = customer_features.merge(negative_balance, on='CustomerID', how='left')
            customer_features['NegativeBalanceDays'] = customer_features['NegativeBalanceDays'].fillna(0)
        else:
            customer_features['NegativeBalanceDays'] = 0
        
        # EMI bounce count (estimate from large recurring debits that fail)
        # For now, set to 0 - in production, this would come from credit bureau
        customer_features['EMIBounceCount'] = 0
        customer_features['ExistingEMI'] = 0  # Would come from credit bureau in production
        
        # Fill missing values
        customer_features['IncomeStability'] = customer_features['IncomeStability'].fillna(0)
        customer_features['AvgExpenseRatio'] = customer_features['AvgExpenseRatio'].fillna(0)
        
        # Merge with customer demographics
        customer_demo = customer_info[['CustomerID', 'CustGender', 'CustLocation', 'Age']].drop_duplicates()
        customer_features = customer_features.merge(customer_demo, on='CustomerID', how='left')
        
        return customer_features
    
    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Complete feature extraction pipeline.
        
        Args:
            df: Raw transaction dataframe
            
        Returns:
            Customer-level features ready for loan eligibility assessment
        """
        # Step 1: Clean data
        df_clean = self.clean_data(df)
        
        # Step 2: Identify salary transactions
        df_salary = self.identify_salary_transactions(df_clean)
        
        # Step 3: Compute monthly aggregates
        monthly_agg = self.compute_monthly_aggregates(df_salary)
        
        # Step 4: Compute customer-level features (pass df_clean for negative balance calculation)
        customer_features = self.compute_customer_features(monthly_agg, df_clean, df_salary)
        
        return customer_features

