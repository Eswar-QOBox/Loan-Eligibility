"""
Flask API Server for Loan Eligibility Prediction System
Provides REST API endpoints for feature extraction and loan eligibility assessment.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
import os
from pathlib import Path
import traceback

# Import our modules
from data_analysis.feature_extractor import FeatureExtractor
from data_analysis.loan_eligibility import LoanEligibilityLabeler
from data_analysis.ml_predictor import get_ml_predictor

app = Flask(__name__)
CORS(app)  # Enable CORS for Flutter app


def convert_to_native_types(obj):
    """
    Convert numpy/pandas types to native Python types for JSON serialization.
    """
    if isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, pd.Series):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_to_native_types(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_to_native_types(item) for item in obj]
    elif pd.isna(obj):
        return None
    else:
        return obj

# Initialize feature extractor and labeler
feature_extractor = FeatureExtractor(min_salary_threshold=20000)
loan_labeler = LoanEligibilityLabeler(
    min_salary=20000,
    expense_ratio_threshold=0.65,
    passing_score=7
)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "Loan Eligibility Prediction API",
        "version": "1.0.0"
    })


@app.route('/predict', methods=['POST'])
def predict_loan_eligibility():
    """
    Predict loan eligibility from bank transaction data.
    
    Request body (JSON):
    {
        "customer_id": "C123456",
        "transactions": [
            {
                "transaction_id": "T1",
                "date": "2024-01-15",
                "amount": 50000,
                "balance": 100000,
                "type": "credit"  // or "debit"
            },
            ...
        ],
        "customer_info": {
            "gender": "M",
            "location": "MUMBAI",
            "dob": "1990-01-01"
        }
    }
    
    OR
    
    {
        "csv_file_path": "path/to/transactions.csv",
        "customer_id": "C123456"  // Optional: specific customer
    }
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Option 1: Process from CSV file path
        if 'csv_file_path' in data:
            csv_path = data['csv_file_path']
            customer_id = data.get('customer_id', None)
            
            if not os.path.exists(csv_path):
                return jsonify({"error": f"CSV file not found: {csv_path}"}), 404
            
            # Load and process
            df_transactions = pd.read_csv(csv_path)
            
            # Filter for specific customer if provided
            if customer_id:
                df_transactions = df_transactions[df_transactions['CustomerID'] == customer_id]
                if len(df_transactions) == 0:
                    return jsonify({"error": f"Customer {customer_id} not found"}), 404
            
            # Extract features
            try:
                customer_features = feature_extractor.extract_features(df_transactions)
            except Exception as e:
                error_msg = str(e)
                if 'TransactionDate' in error_msg:
                    return jsonify({
                        "error": f"Date parsing error: {error_msg}. Please ensure your CSV has a 'TransactionDate' column with dates in DD/MM/YY format."
                    }), 400
                return jsonify({"error": f"Feature extraction failed: {error_msg}"}), 500
            
            # Check if features were extracted
            if len(customer_features) == 0:
                return jsonify({"error": "No features could be extracted. Please check your CSV file has valid transaction data."}), 400
            
            # If specific customer requested, filter
            if customer_id:
                customer_features = customer_features[customer_features['CustomerID'] == customer_id]
                if len(customer_features) == 0:
                    return jsonify({"error": f"No features extracted for customer {customer_id}"}), 404
                customer_dict = customer_features.iloc[0].to_dict()
            else:
                # If no customer ID specified but only one customer, use that one
                if len(customer_features) == 1:
                    customer_dict = customer_features.iloc[0].to_dict()
                else:
                    # Return all customers
                    customers_dict = customer_features.to_dict('records')
                    customers_dict = convert_to_native_types(customers_dict)
                    
                    response_data = {
                        "message": "Processing all customers",
                        "total_customers": len(customers_dict),
                        "customers": customers_dict
                    }
                    
                    return jsonify(convert_to_native_types(response_data)), 200
        
        # Option 2: Process from transaction list
        elif 'transactions' in data:
            customer_id = data.get('customer_id', 'UNKNOWN')
            transactions = data['transactions']
            customer_info = data.get('customer_info', {})
            
            # Convert to DataFrame
            df_transactions = pd.DataFrame(transactions)
            
            # Standardize column names
            df_transactions['CustomerID'] = customer_id
            df_transactions['TransactionDate'] = pd.to_datetime(df_transactions['date'])
            df_transactions['TransactionAmount (INR)'] = df_transactions['amount']
            df_transactions['CustAccountBalance'] = df_transactions['balance']
            df_transactions['TransactionID'] = df_transactions.get('transaction_id', range(len(df_transactions)))
            df_transactions['CustGender'] = customer_info.get('gender', '')
            df_transactions['CustLocation'] = customer_info.get('location', '')
            df_transactions['CustomerDOB'] = pd.to_datetime(customer_info.get('dob', '1990-01-01'))
            df_transactions['TransactionTime'] = 0  # Default
            
            # Extract features
            customer_features = feature_extractor.extract_features(df_transactions)
            
            if len(customer_features) == 0:
                return jsonify({"error": "Failed to extract features"}), 500
            
            customer_dict = customer_features.iloc[0].to_dict()
        
        else:
            return jsonify({"error": "Invalid request format. Provide 'csv_file_path' or 'transactions'"}), 400
        
        # Generate loan eligibility prediction
        label, score, rule_results = loan_labeler.generate_label(customer_dict)
        explanation = loan_labeler.get_explanation(customer_dict)
        
        # Prepare response
        response = {
            "customer_id": str(customer_dict.get('CustomerID', customer_id)),
            "prediction": label,
            "confidence": float(score / 10.0),  # Normalize to 0-1
            "score": int(score),
            "max_score": 10,
            "explanation": explanation,
            "financial_summary": {
                "avg_monthly_income": float(customer_dict.get('AvgMonthlyIncome', 0)),
                "avg_monthly_expense": float(customer_dict.get('AvgMonthlyExpense', 0)),
                "avg_monthly_savings": float(customer_dict.get('AvgMonthlySavings', 0)),
                "expense_ratio": float(customer_dict.get('AvgExpenseRatio', 0)),
                "avg_balance": float(customer_dict.get('AvgBalance', 0)),
                "income_stability": float(customer_dict.get('IncomeStability', 0))
            },
            "rule_assessment": {
                "income_sufficient": bool(rule_results.get('income_sufficient', False)),
                "expense_ratio_acceptable": bool(rule_results.get('expense_ratio_acceptable', False)),
                "savings_adequate": bool(rule_results.get('savings_adequate', False)),
                "balance_sufficient": bool(rule_results.get('balance_sufficient', False)),
                "income_stable": bool(rule_results.get('income_stable', False))
            }
        }
        
        # Convert numpy/pandas types to native Python types
        response = convert_to_native_types(response)
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route('/extract-features', methods=['POST'])
def extract_features():
    """
    Extract features from bank transaction data without generating labels.
    
    Request body:
    {
        "csv_file_path": "path/to/transactions.csv",
        "customer_id": "C123456"  // Optional
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'csv_file_path' not in data:
            return jsonify({"error": "csv_file_path required"}), 400
        
        csv_path = data['csv_file_path']
        customer_id = data.get('customer_id', None)
        
        if not os.path.exists(csv_path):
            return jsonify({"error": f"CSV file not found: {csv_path}"}), 404
        
        # Load and process
        df_transactions = pd.read_csv(csv_path)
        
        if customer_id:
            df_transactions = df_transactions[df_transactions['CustomerID'] == customer_id]
        
        # Extract features
        customer_features = feature_extractor.extract_features(df_transactions)
        
        # Convert to JSON-serializable format
        features_dict = customer_features.to_dict('records')
        
        # Convert numpy/pandas types to native Python types
        features_dict = convert_to_native_types(features_dict)
        
        response_data = {
            "total_customers": len(features_dict),
            "features": features_dict
        }
        
        return jsonify(convert_to_native_types(response_data)), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route('/batch-predict', methods=['POST'])
def batch_predict():
    """
    Predict loan eligibility for multiple customers from CSV file.
    
    Request body:
    {
        "csv_file_path": "path/to/transactions.csv",
        "customer_ids": ["C1", "C2", ...]  // Optional: specific customers
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'csv_file_path' not in data:
            return jsonify({"error": "csv_file_path required"}), 400
        
        csv_path = data['csv_file_path']
        customer_ids = data.get('customer_ids', None)
        
        if not os.path.exists(csv_path):
            return jsonify({"error": f"CSV file not found: {csv_path}"}), 404
        
        # Load and process
        df_transactions = pd.read_csv(csv_path)
        
        if customer_ids:
            df_transactions = df_transactions[df_transactions['CustomerID'].isin(customer_ids)]
        
        # Extract features
        customer_features = feature_extractor.extract_features(df_transactions)
        
        # Generate labels for all customers
        df_labeled = loan_labeler.label_customers(customer_features)
        
        # Prepare response
        results = []
        for _, row in df_labeled.iterrows():
            customer_dict = row.to_dict()
            label, score, rule_results = loan_labeler.generate_label(customer_dict)
            
            results.append({
                "customer_id": customer_dict.get('CustomerID'),
                "prediction": label,
                "score": int(score),
                "financial_summary": {
                    "avg_monthly_income": float(customer_dict.get('AvgMonthlyIncome', 0)),
                    "avg_monthly_expense": float(customer_dict.get('AvgMonthlyExpense', 0)),
                    "expense_ratio": float(customer_dict.get('AvgExpenseRatio', 0))
                }
            })
        
        return jsonify({
            "total_customers": len(results),
            "eligible_count": sum(1 for r in results if r['prediction'] == 'YES'),
            "not_eligible_count": sum(1 for r in results if r['prediction'] == 'NO'),
            "results": results
        }), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route('/upload-pdf', methods=['POST'])
def upload_pdf():
    """
    Upload PDF bank statement and generate loan prediction.
    
    Request: multipart/form-data with 'file' field (PDF file)
    Optional: 'customer_id', 'dob', 'gender', 'location' in form data
    """
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({"error": "File must be PDF format"}), 400
        
        # Get optional customer info from form data
        customer_id = request.form.get('customer_id', 'CUSTOMER001')
        customer_dob = request.form.get('dob', '01/01/1990')
        customer_gender = request.form.get('gender', 'M')
        customer_location = request.form.get('location', 'MUMBAI')
        
        # Save uploaded file temporarily
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        file_path = upload_dir / file.filename
        file.save(str(file_path))
        
        print(f"Processing PDF file: {file.filename}...")
        
        # Import PDF converter
        from data.pdf_to_csv_converter import process_icici_pdf
        
        # Convert PDF to CSV
        csv_path = upload_dir / f"{Path(file.filename).stem}_transactions.csv"
        try:
            df_transactions = process_icici_pdf(
                str(file_path),
                str(csv_path),
                customer_id=customer_id,
                customer_info={
                    'DOB': customer_dob,
                    'Gender': customer_gender,
                    'Location': customer_location
                }
            )
            print(f"Converted PDF to CSV: {len(df_transactions)} transactions")
        except Exception as e:
            return jsonify({
                "error": f"Failed to process PDF: {str(e)}",
                "traceback": traceback.format_exc()
            }), 500
        
        # Process the CSV for prediction
        print("Extracting features...")
        customer_features = feature_extractor.extract_features(df_transactions)
        print(f"Extracted features for {len(customer_features)} customers")
        
        # Check if features were extracted
        if len(customer_features) == 0:
            return jsonify({"error": "No features could be extracted from the PDF"}), 400
        
        # Get customer data
        customer_dict = customer_features.iloc[0].to_dict()
        
        # Check if ML prediction is requested
        use_ml = request.form.get('use_ml', 'false').lower() == 'true'
        ml_prediction = None
        ml_probability = None
        ml_feature_importance = None
        
        # Generate loan eligibility prediction with risk scoring
        try:
            label, score, rule_results, risk_assessment = loan_labeler.generate_label_with_risk(customer_dict)
        except:
            # Fallback to basic prediction if risk scorer fails
            label, score, rule_results = loan_labeler.generate_label(customer_dict)
            risk_assessment = None
        
        # ML Prediction (if requested and available)
        if use_ml and ML_AVAILABLE:
            try:
                ml_predictor = get_ml_predictor(models_dir="models")
                if ml_predictor:
                    ml_prediction, ml_probability, ml_feature_importance = ml_predictor.predict(customer_dict)
                    # Override rule-based prediction with ML if ML is requested
                    if ml_prediction:
                        label = ml_prediction
                        score = int(ml_probability * 10)  # Convert probability to 0-10 score
            except Exception as e:
                print(f"ML prediction error: {e}")
                # Fallback to rule-based
        
        explanation = loan_labeler.get_explanation(customer_dict)
        
        # Prepare response
        response = {
            "customer_id": str(customer_dict.get('CustomerID', customer_id)),
            "prediction": label,
            "confidence": float(score / 10.0),
            "score": int(score),
            "max_score": 10,
            "explanation": explanation,
            "financial_summary": {
                "avg_monthly_income": float(customer_dict.get('AvgMonthlyIncome', 0)),
                "avg_monthly_expense": float(customer_dict.get('AvgMonthlyExpense', 0)),
                "avg_monthly_savings": float(customer_dict.get('AvgMonthlySavings', 0)),
                "expense_ratio": float(customer_dict.get('AvgExpenseRatio', 0)),
                "avg_balance": float(customer_dict.get('AvgBalance', 0)),
                "income_stability": float(customer_dict.get('IncomeStability', 0))
            },
            "rule_assessment": {
                "income_sufficient": bool(rule_results.get('income_sufficient', False)),
                "expense_ratio_acceptable": bool(rule_results.get('expense_ratio_acceptable', False)),
                "savings_adequate": bool(rule_results.get('savings_adequate', False)),
                "balance_sufficient": bool(rule_results.get('balance_sufficient', False)),
                "income_stable": bool(rule_results.get('income_stable', False))
            },
            "transaction_summary": {
                "total_transactions": int(customer_dict.get('TotalTransactions', 0)),
                "months_observed": int(customer_dict.get('MonthsObserved', 0))
            },
            "prediction_method": "ml" if use_ml and ml_prediction else "rules"
        }
        
        # Add ML prediction details if available
        if ml_prediction and ml_probability is not None:
            response["ml_prediction"] = {
                "prediction": ml_prediction,
                "probability": float(ml_probability),
                "confidence": float(ml_probability),
                "feature_importance": {k: float(v) for k, v in ml_feature_importance.items()} if ml_feature_importance else {}
            }
        
        # Add risk assessment if available
        if risk_assessment:
            response["risk_assessment"] = {
                "risk_score": float(risk_assessment.get('risk_score', 0)),
                "risk_level": risk_assessment.get('risk_level', 'Unknown'),
                "decision": risk_assessment.get('decision', 'Unknown'),
                "interest_range": risk_assessment.get('interest_range', 'N/A'),
                "max_affordable_emi": float(risk_assessment.get('max_affordable_emi', 0)),
                "max_loan_amount": float(risk_assessment.get('max_loan_amount', 0)),
                "risk_breakdown": {
                    "surplus_risk": float(risk_assessment.get('risk_breakdown', {}).get('surplus_risk', 0)),
                    "foir_risk": float(risk_assessment.get('risk_breakdown', {}).get('foir_risk', 0)),
                    "expense_risk": float(risk_assessment.get('risk_breakdown', {}).get('expense_risk', 0)),
                    "salary_risk": float(risk_assessment.get('risk_breakdown', {}).get('salary_risk', 0)),
                    "discipline_risk": float(risk_assessment.get('risk_breakdown', {}).get('discipline_risk', 0)),
                    # Calculation values
                    "surplus_ratio": float(risk_assessment.get('risk_breakdown', {}).get('surplus_ratio', 0)),
                    "foir": float(risk_assessment.get('risk_breakdown', {}).get('foir', 0)),
                    "expense_ratio": float(risk_assessment.get('risk_breakdown', {}).get('expense_ratio', 0)),
                    "salary_consistency": float(risk_assessment.get('risk_breakdown', {}).get('salary_consistency', 0)),
                    "negative_balance_days": int(risk_assessment.get('risk_breakdown', {}).get('negative_balance_days', 0)),
                    "emi_bounce_count": int(risk_assessment.get('risk_breakdown', {}).get('emi_bounce_count', 0))
                }
            }
        
        # Convert numpy/pandas types to native Python types
        response = convert_to_native_types(response)
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


if __name__ == '__main__':
    # Create necessary directories
    Path("uploads").mkdir(exist_ok=True)
    Path("results").mkdir(exist_ok=True)
    
    # Run Flask app
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    print(f"Starting Loan Eligibility Prediction API on port {port}")
    print(f"API Documentation:")
    print(f"   - Health Check: GET /health")
    print(f"   - Predict: POST /predict")
    print(f"   - Upload PDF: POST /upload-pdf (Main endpoint for PDF bank statements)")
    print(f"   - Extract Features: POST /extract-features")
    print(f"   - Batch Predict: POST /batch-predict")
    
    app.run(host='0.0.0.0', port=port, debug=debug)

