"""
Machine Learning Model Training Module
Trains ML models on rule-based labels for loan eligibility prediction
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report, confusion_matrix
)
import joblib
from pathlib import Path
from typing import Dict, Tuple, List
import xgboost as xgb


class LoanMLTrainer:
    """
    Machine Learning model trainer for loan eligibility prediction.
    Uses rule-based labels as training data.
    """
    
    def __init__(self, models_dir: str = "models"):
        """
        Initialize ML Trainer.
        
        Args:
            models_dir: Directory to save trained models
        """
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(exist_ok=True)
        
        self.scaler = StandardScaler()
        self.models = {}
        self.feature_names = []
        self.is_trained = False
    
    def prepare_features(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prepare features and labels for ML training.
        
        Args:
            df: Labeled customer features dataframe
            
        Returns:
            Tuple of (features_df, labels_series)
        """
        # Select ML features (exclude IDs and labels)
        feature_cols = [
            'AvgMonthlyIncome',
            'AvgMonthlyExpense',
            'AvgMonthlySavings',
            'AvgExpenseRatio',
            'AvgBalance',
            'IncomeStability',
            'SalaryConsistency',
            'MonthsObserved',
            'TotalTransactions',
            'IncomeStd',
            'ExpenseStd',
            'MinIncome',
            'MaxIncome',
            'NegativeBalanceDays',
        ]
        
        # Filter available features
        available_features = [col for col in feature_cols if col in df.columns]
        
        # Add demographic features if available
        if 'Age' in df.columns:
            available_features.append('Age')
        if 'CustGender' in df.columns:
            # Encode gender
            df = df.copy()
            df['Gender_M'] = (df['CustGender'] == 'M').astype(int)
            available_features.append('Gender_M')
        
        # Extract features
        X = df[available_features].copy()
        
        # Handle missing values
        X = X.fillna(0)
        
        # Handle infinite values
        X = X.replace([np.inf, -np.inf], 0)
        
        # Extract labels (convert YES/NO to 1/0)
        y = (df['LoanEligibility'] == 'YES').astype(int)
        
        self.feature_names = available_features
        
        return X, y
    
    def train_models(self, X: pd.DataFrame, y: pd.Series, test_size: float = 0.2) -> Dict:
        """
        Train multiple ML models and return evaluation metrics.
        
        Args:
            X: Feature dataframe
            y: Labels (0/1)
            test_size: Test set size (default: 0.2)
            
        Returns:
            Dictionary with model performance metrics
        """
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Initialize models
        models = {
            'logistic_regression': LogisticRegression(
                max_iter=1000,
                random_state=42,
                class_weight='balanced'
            ),
            'random_forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                random_state=42,
                class_weight='balanced'
            ),
            'gradient_boosting': GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )
        }
        
        # Add XGBoost if available
        if 'XGBOOST_AVAILABLE' in globals() and XGBOOST_AVAILABLE:
            models['xgboost'] = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                random_state=42,
                eval_metric='logloss'
            )
        
        results = {}
        
        # Train each model
        for model_name, model in models.items():
            print(f"\nTraining {model_name}...")
            
            # Use scaled features for logistic regression, raw for tree-based
            if model_name == 'logistic_regression':
                model.fit(X_train_scaled, y_train)
                y_pred = model.predict(X_test_scaled)
                y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                y_pred_proba = model.predict_proba(X_test)[:, 1]
            
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, zero_division=0)
            recall = recall_score(y_test, y_pred, zero_division=0)
            f1 = f1_score(y_test, y_pred, zero_division=0)
            
            try:
                roc_auc = roc_auc_score(y_test, y_pred_proba)
            except:
                roc_auc = 0.0
            
            results[model_name] = {
                'model': model,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'roc_auc': roc_auc,
                'predictions': y_pred,
                'probabilities': y_pred_proba
            }
            
            print(f"  Accuracy: {accuracy:.4f}")
            print(f"  F1 Score: {f1:.4f}")
            print(f"  ROC AUC: {roc_auc:.4f}")
        
        # Select best model (highest F1 score)
        best_model_name = max(results.keys(), key=lambda k: results[k]['f1_score'])
        best_model = results[best_model_name]['model']
        
        print(f"\n{'='*60}")
        print(f"Best Model: {best_model_name}")
        print(f"F1 Score: {results[best_model_name]['f1_score']:.4f}")
        print(f"Accuracy: {results[best_model_name]['accuracy']:.4f}")
        print(f"{'='*60}")
        
        # Save models
        self.models = results
        self.best_model_name = best_model_name
        self.best_model = best_model
        self.is_trained = True
        
        return results
    
    def save_models(self):
        """Save trained models to disk."""
        if not self.is_trained:
            raise ValueError("Models not trained yet. Call train_models() first.")
        
        # Save scaler
        joblib.dump(self.scaler, self.models_dir / 'scaler.pkl')
        
        # Save best model
        if self.best_model_name == 'logistic_regression':
            joblib.dump(self.best_model, self.models_dir / 'best_model.pkl')
        else:
            joblib.dump(self.best_model, self.models_dir / 'best_model.pkl')
        
        # Save feature names
        with open(self.models_dir / 'feature_names.txt', 'w') as f:
            f.write('\n'.join(self.feature_names))
        
        # Save model metadata
        metadata = {
            'best_model': self.best_model_name,
            'feature_names': self.feature_names,
            'metrics': {
                name: {
                    'accuracy': results['accuracy'],
                    'f1_score': results['f1_score'],
                    'roc_auc': results['roc_auc']
                }
                for name, results in self.models.items()
            }
        }
        
        import json
        with open(self.models_dir / 'model_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"\nModels saved to {self.models_dir}/")
    
    def load_models(self):
        """Load trained models from disk."""
        # Load scaler
        self.scaler = joblib.load(self.models_dir / 'scaler.pkl')
        
        # Load best model
        self.best_model = joblib.load(self.models_dir / 'best_model.pkl')
        
        # Load feature names
        with open(self.models_dir / 'feature_names.txt', 'r') as f:
            self.feature_names = [line.strip() for line in f.readlines()]
        
        # Load metadata
        import json
        with open(self.models_dir / 'model_metadata.json', 'r') as f:
            metadata = json.load(f)
            self.best_model_name = metadata['best_model']
        
        self.is_trained = True
        print(f"Models loaded from {self.models_dir}/")
    
    def predict(self, customer_features: Dict) -> Tuple[str, float, Dict]:
        """
        Predict loan eligibility for a customer.
        
        Args:
            customer_features: Dictionary with customer features
            
        Returns:
            Tuple of (prediction, probability, feature_importance)
        """
        if not self.is_trained:
            raise ValueError("Models not trained/loaded. Train or load models first.")
        
        # Prepare feature vector
        feature_vector = []
        for feature_name in self.feature_names:
            value = customer_features.get(feature_name, 0)
            if pd.isna(value) or np.isinf(value):
                value = 0
            feature_vector.append(float(value))
        
        X = pd.DataFrame([feature_vector], columns=self.feature_names)
        
        # Scale if logistic regression
        if self.best_model_name == 'logistic_regression':
            X_scaled = self.scaler.transform(X)
            probability = self.best_model.predict_proba(X_scaled)[0, 1]
            prediction = self.best_model.predict(X_scaled)[0]
        else:
            probability = self.best_model.predict_proba(X)[0, 1]
            prediction = self.best_model.predict(X)[0]
        
        # Get feature importance if available
        feature_importance = {}
        if hasattr(self.best_model, 'feature_importances_'):
            importances = self.best_model.feature_importances_
            feature_importance = dict(zip(self.feature_names, importances))
        elif hasattr(self.best_model, 'coef_'):
            # For logistic regression
            coef = self.best_model.coef_[0]
            feature_importance = dict(zip(self.feature_names, coef))
        
        label = "YES" if prediction == 1 else "NO"
        
        return label, float(probability), feature_importance


def train_ml_models(
    labeled_data_path: str,
    models_dir: str = "models",
    test_size: float = 0.2
) -> Dict:
    """
    Complete ML training pipeline.
    
    Args:
        labeled_data_path: Path to labeled customer features CSV
        models_dir: Directory to save models
        test_size: Test set size
        
    Returns:
        Training results dictionary
    """
    print("="*60)
    print("ML MODEL TRAINING PIPELINE")
    print("="*60)
    
    # Load labeled data
    print(f"\n[1/4] Loading labeled data: {labeled_data_path}")
    df = pd.read_csv(labeled_data_path)
    print(f"Loaded {len(df)} labeled customers")
    
    # Initialize trainer
    print(f"\n[2/4] Preparing features for ML training")
    trainer = LoanMLTrainer(models_dir=models_dir)
    X, y = trainer.prepare_features(df)
    
    print(f"Features: {len(X.columns)}")
    print(f"Training samples: {len(X)}")
    print(f"Positive samples (YES): {y.sum()} ({y.mean()*100:.1f}%)")
    print(f"Negative samples (NO): {(1-y).sum()} ({(1-y.mean())*100:.1f}%)")
    
    # Train models
    print(f"\n[3/4] Training ML models...")
    results = trainer.train_models(X, y, test_size=test_size)
    
    # Save models
    print(f"\n[4/4] Saving trained models...")
    trainer.save_models()
    
    return results


if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    # Default paths
    if len(sys.argv) > 1:
        labeled_data_path = sys.argv[1]
    else:
        # Try to find labeled data
        possible_paths = [
            "results/labeled_customers.csv",
            "data/labeled_customers.csv",
            "../results/labeled_customers.csv"
        ]
        labeled_data_path = None
        for path in possible_paths:
            if Path(path).exists():
                labeled_data_path = path
                break
        
        if not labeled_data_path:
            print("ERROR: No labeled data found. Please provide path to labeled CSV.")
            print("Usage: python ml_trainer.py <path_to_labeled_data.csv>")
            sys.exit(1)
    
    train_ml_models(labeled_data_path)

