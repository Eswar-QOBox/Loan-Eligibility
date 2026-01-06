"""
Machine Learning Prediction Module
Loads trained ML models and makes predictions
"""

import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path
from typing import Dict, Tuple, Optional
from .ml_trainer import LoanMLTrainer


class LoanMLPredictor:
    """
    ML-based loan eligibility predictor.
    Uses trained models to make predictions.
    """
    
    def __init__(self, models_dir: str = "models"):
        """
        Initialize ML Predictor.
        
        Args:
            models_dir: Directory containing trained models
        """
        self.models_dir = Path(models_dir)
        self.trainer = LoanMLTrainer(models_dir=models_dir)
        self.is_loaded = False
    
    def load_models(self) -> bool:
        """
        Load trained models from disk.
        
        Returns:
            True if models loaded successfully, False otherwise
        """
        try:
            if not (self.models_dir / 'best_model.pkl').exists():
                return False
            
            self.trainer.load_models()
            self.is_loaded = True
            return True
        except Exception as e:
            print(f"Error loading ML models: {e}")
            return False
    
    def predict(self, customer_features: Dict) -> Tuple[str, float, Dict]:
        """
        Predict loan eligibility using ML model.
        
        Args:
            customer_features: Dictionary with customer features
            
        Returns:
            Tuple of (prediction, probability, feature_importance)
        """
        if not self.is_loaded:
            if not self.load_models():
                raise ValueError("ML models not available. Train models first.")
        
        return self.trainer.predict(customer_features)
    
    def get_model_info(self) -> Dict:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model metadata
        """
        if not self.is_loaded:
            if not self.load_models():
                return {}
        
        try:
            with open(self.models_dir / 'model_metadata.json', 'r') as f:
                return json.load(f)
        except:
            return {
                'best_model': self.trainer.best_model_name if hasattr(self.trainer, 'best_model_name') else 'unknown',
                'feature_names': self.trainer.feature_names if hasattr(self.trainer, 'feature_names') else []
            }


# Global ML predictor instance
_ml_predictor = None

def get_ml_predictor(models_dir: str = "models") -> Optional[LoanMLPredictor]:
    """
    Get or create global ML predictor instance.
    
    Args:
        models_dir: Directory containing trained models
        
    Returns:
        LoanMLPredictor instance or None if models not available
    """
    global _ml_predictor
    
    if _ml_predictor is None:
        _ml_predictor = LoanMLPredictor(models_dir=models_dir)
        if not _ml_predictor.load_models():
            return None
    
    return _ml_predictor

