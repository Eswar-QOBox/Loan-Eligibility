# Flutter API Integration Guide

## ✅ Yes! Flask Backend + Flutter App Integration

The Flask backend is **fully ready** to receive requests from your Flutter app. Here's how it works:

---

## 🔄 Data Flow

```
Flutter App (UI)
    ↓
[User Input: CSV path or transactions]
    ↓
[ApiService] → HTTP POST Request
    ↓
Flask Backend (app.py)
    ↓
[Feature Extractor] → Extract financial features
    ↓
[Loan Eligibility Labeler] → Rule-based scoring
    ↓
JSON Response
    ↓
Flutter App (Display Results)
```

---

## 📱 What's Been Created

### 1. **Models** (`lib/models/loan_prediction.dart`)
- `LoanPredictionRequest` - Request data structure
- `LoanPredictionResponse` - Response data structure
- `FinancialSummary` - Financial metrics
- `RuleAssessment` - Rule evaluation results

### 2. **API Service** (`lib/services/api_service.dart`)
- `predictFromCsv()` - Predict from CSV file path
- `predictFromTransactions()` - Predict from transaction list
- `uploadCsv()` - Upload CSV file
- `batchPredict()` - Batch processing
- `healthCheck()` - Check API status

### 3. **UI Screen** (`lib/screens/loan_prediction_screen.dart`)
- Input fields for CSV path and customer ID
- API health status indicator
- Prediction results display
- Financial summary cards
- Rule assessment visualization

---

## 🚀 Setup Instructions

### 1. Install Dependencies

```bash
cd Flutter_app/interview
flutter pub get
```

### 2. Update API Base URL

Edit `lib/services/api_service.dart`:

```dart
// For local development (web/desktop)
static const String baseUrl = 'http://localhost:5000';

// For mobile testing (use your computer's IP)
static const String baseUrl = 'http://192.168.1.100:5000';
```

**To find your IP address:**
- Windows: `ipconfig` → Look for IPv4 Address
- Mac/Linux: `ifconfig` → Look for inet address

### 3. Start Flask Server

```bash
cd "flask backend"
python app.py
```

### 4. Run Flutter App

```bash
cd Flutter_app/interview
flutter run
```

---

## 📡 API Endpoints Available

### 1. **POST /predict**
Predict loan eligibility from CSV or transactions

**From Flutter:**
```dart
final prediction = await ApiService.predictFromCsv(
  csvFilePath: '/path/to/bank_transactions.csv',
  customerId: 'C123456', // Optional
);
```

### 2. **POST /upload-csv**
Upload CSV file and process

**From Flutter:**
```dart
final result = await ApiService.uploadCsv('/path/to/file.csv');
```

### 3. **POST /batch-predict**
Process multiple customers

**From Flutter:**
```dart
final result = await ApiService.batchPredict(
  csvFilePath: '/path/to/file.csv',
  customerIds: ['C1', 'C2', 'C3'], // Optional
);
```

---

## 🎯 Usage Examples

### Example 1: Predict from CSV File Path

```dart
try {
  final prediction = await ApiService.predictFromCsv(
    csvFilePath: 'C:/Users/YourName/bank_transactions.csv',
    customerId: 'C5841053',
  );
  
  print('Prediction: ${prediction.prediction}');
  print('Score: ${prediction.score}/10');
  print('Income: ₹${prediction.financialSummary.avgMonthlyIncome}');
} catch (e) {
  print('Error: $e');
}
```

### Example 2: Predict from Transaction List

```dart
final transactions = [
  Transaction(
    transactionId: 'T1',
    date: '2024-01-15',
    amount: 50000,
    balance: 100000,
    type: 'credit',
  ),
  // ... more transactions
];

final customerInfo = CustomerInfo(
  gender: 'M',
  location: 'MUMBAI',
  dob: '1990-01-01',
);

final prediction = await ApiService.predictFromTransactions(
  customerId: 'C123456',
  transactions: transactions,
  customerInfo: customerInfo,
);
```

---

## 🔧 Configuration

### For Mobile Testing

1. **Find your computer's IP:**
   ```bash
   # Windows
   ipconfig
   
   # Mac/Linux
   ifconfig
   ```

2. **Update baseUrl in api_service.dart:**
   ```dart
   static const String baseUrl = 'http://YOUR_IP:5000';
   ```

3. **Ensure Flask allows external connections:**
   - Flask already runs on `0.0.0.0:5000` (allows external connections)
   - Make sure firewall allows port 5000

### For Web/Desktop

Use `http://localhost:5000` (default)

---

## 📊 Response Structure

The API returns:

```json
{
  "customer_id": "C123456",
  "prediction": "YES",
  "confidence": 0.8,
  "score": 8,
  "max_score": 10,
  "explanation": "Loan Eligibility: YES...",
  "financial_summary": {
    "avg_monthly_income": 50000.0,
    "avg_monthly_expense": 30000.0,
    "expense_ratio": 0.6,
    "avg_balance": 100000.0
  },
  "rule_assessment": {
    "income_sufficient": true,
    "expense_ratio_acceptable": true,
    "savings_adequate": true,
    "balance_sufficient": true,
    "income_stable": true
  }
}
```

---

## ✅ Testing

1. **Test API Health:**
   - The app shows API status on the main screen
   - Green = Connected, Red = Offline

2. **Test with Sample Data:**
   - Click "Test with Sample Data" button
   - Uses hardcoded transactions for testing

3. **Test with Real CSV:**
   - Enter CSV file path
   - Optionally enter customer ID
   - Click "Predict from CSV"

---

## 🐛 Troubleshooting

### API Connection Failed

1. **Check Flask server is running:**
   ```bash
   cd "flask backend"
   python app.py
   ```

2. **Check baseUrl in api_service.dart:**
   - For mobile: Use IP address, not localhost
   - For web: Use localhost

3. **Check firewall:**
   - Allow port 5000 in Windows Firewall

### CORS Errors (Web)

Flask already has CORS enabled via `Flask-CORS`, so this shouldn't be an issue.

### File Path Issues

- Use absolute paths for CSV files
- Windows: `C:/Users/Name/file.csv`
- Mobile: May need file picker instead of text input

---

## 🎨 Next Steps

1. **Add File Picker:**
   - Use `file_picker` package for better file selection
   - Update `pubspec.yaml`:
     ```yaml
     dependencies:
       file_picker: ^6.0.0
     ```

2. **Add Loading States:**
   - Already implemented in the screen
   - Shows spinner during API calls

3. **Add Error Handling:**
   - Already implemented
   - Shows error messages in red cards

4. **Add Data Visualization:**
   - Use `fl_chart` or `charts_flutter` for graphs
   - Show expense trends, income stability, etc.

---

## ✨ Summary

**Yes, you can fully manage input from Flutter app!**

- ✅ Flask backend ready to receive requests
- ✅ Flutter API service created
- ✅ UI screen with input forms
- ✅ Results display with all details
- ✅ Error handling and loading states
- ✅ Health check functionality

**Just run both servers and start testing!** 🚀

