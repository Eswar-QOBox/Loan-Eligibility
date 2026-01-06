"""
Test script for Flask API endpoints
Run this after starting the Flask server to test all endpoints.
"""

import requests
import json

BASE_URL = "http://localhost:5000"


def test_health_check():
    """Test health check endpoint."""
    print("\n" + "="*60)
    print("Testing: GET /health")
    print("="*60)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_predict_from_csv():
    """Test prediction from CSV file path."""
    print("\n" + "="*60)
    print("Testing: POST /predict (CSV file path)")
    print("="*60)
    
    # Update this path to your actual CSV file
    payload = {
        "csv_file_path": r"c:\Users\rcbes\AppData\Local\Temp\cf115141-8635-4863-a799-93e07b676e48_bank_transactions.zip.e48\bank_transactions.csv",
        "customer_id": "C5841053"  # Optional: specific customer
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Customer ID: {result.get('customer_id')}")
        print(f"Prediction: {result.get('prediction')}")
        print(f"Score: {result.get('score')}/10")
        print(f"Confidence: {result.get('confidence')}")
        print(f"\nFinancial Summary:")
        for key, value in result.get('financial_summary', {}).items():
            print(f"  {key}: {value}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_predict_from_transactions():
    """Test prediction from transaction list."""
    print("\n" + "="*60)
    print("Testing: POST /predict (Transaction list)")
    print("="*60)
    
    payload = {
        "customer_id": "C123456",
        "transactions": [
            {
                "transaction_id": "T1",
                "date": "2024-01-15",
                "amount": 50000,
                "balance": 100000,
                "type": "credit"
            },
            {
                "transaction_id": "T2",
                "date": "2024-01-20",
                "amount": 5000,
                "balance": 95000,
                "type": "debit"
            },
            {
                "transaction_id": "T3",
                "date": "2024-02-15",
                "amount": 50000,
                "balance": 145000,
                "type": "credit"
            }
        ],
        "customer_info": {
            "gender": "M",
            "location": "MUMBAI",
            "dob": "1990-01-01"
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/predict",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Prediction: {result.get('prediction')}")
        print(f"Score: {result.get('score')}/10")
        print(f"\nExplanation:\n{result.get('explanation')}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_extract_features():
    """Test feature extraction endpoint."""
    print("\n" + "="*60)
    print("Testing: POST /extract-features")
    print("="*60)
    
    payload = {
        "csv_file_path": r"c:\Users\rcbes\AppData\Local\Temp\cf115141-8635-4863-a799-93e07b676e48_bank_transactions.zip.e48\bank_transactions.csv",
        "customer_id": "C5841053"
    }
    
    response = requests.post(
        f"{BASE_URL}/extract-features",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Total Customers: {result.get('total_customers')}")
        if result.get('features'):
            print(f"\nSample Features:")
            sample = result['features'][0]
            for key, value in list(sample.items())[:10]:  # Show first 10 features
                print(f"  {key}: {value}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def test_batch_predict():
    """Test batch prediction endpoint."""
    print("\n" + "="*60)
    print("Testing: POST /batch-predict")
    print("="*60)
    
    payload = {
        "csv_file_path": r"c:\Users\rcbes\AppData\Local\Temp\cf115141-8635-4863-a799-93e07b676e48_bank_transactions.zip.e48\bank_transactions.csv",
        "customer_ids": ["C5841053", "C2142763"]  # Optional: specific customers
    }
    
    response = requests.post(
        f"{BASE_URL}/batch-predict",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"Total Customers: {result.get('total_customers')}")
        print(f"Eligible: {result.get('eligible_count')}")
        print(f"Not Eligible: {result.get('not_eligible_count')}")
        print(f"\nSample Results:")
        for res in result.get('results', [])[:3]:  # Show first 3
            print(f"  {res.get('customer_id')}: {res.get('prediction')} (Score: {res.get('score')})")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


def main():
    """Run all tests."""
    print("="*60)
    print("Flask API Test Suite")
    print("="*60)
    print(f"\nMake sure Flask server is running at {BASE_URL}")
    print("Start server with: python app.py")
    
    input("\nPress Enter to start testing...")
    
    results = []
    
    results.append(("Health Check", test_health_check()))
    results.append(("Extract Features", test_extract_features()))
    results.append(("Predict from CSV", test_predict_from_csv()))
    results.append(("Predict from Transactions", test_predict_from_transactions()))
    results.append(("Batch Predict", test_batch_predict()))
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    for test_name, passed in results:
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    total_passed = sum(1 for _, passed in results if passed)
    print(f"\nTotal: {total_passed}/{len(results)} tests passed")


if __name__ == "__main__":
    main()

