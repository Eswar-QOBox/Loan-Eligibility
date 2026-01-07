# 🏦 AI-Powered Loan Eligibility & Risk Assessment System

A comprehensive loan eligibility prediction system with rule-based risk scoring (0-100), PDF bank statement processing, and a modern Flutter frontend.

## 📌 Overview

This application predicts loan eligibility and calculates a comprehensive risk score (0-100) using **rule-based algorithms** and **machine learning models** trained on financial and banking data. The system processes ICICI bank statement PDFs and provides detailed risk assessments with explainable decision-making.

The system is designed to assist **banks and financial institutions** in making faster, more transparent, and explainable loan decisions.

---

## 🚀 Key Features

### Core Functionality
* ✅ **Loan Eligibility Prediction** (YES/NO) with confidence scores
* 📊 **Rule-Based Risk Scoring** (0-100 scale)
* 🎯 **Risk Breakdown** with detailed calculations for each component
* 📄 **PDF Bank Statement Processing** (ICICI format supported)
* 💰 **Loan Affordability Calculator** with dynamic tenure selection
* 📈 **Financial Summary** with income, expense, and savings analysis
* 🔍 **Explainable Decision-Making** with rule-by-rule breakdown

### Risk Assessment Components
* **Surplus Ratio Risk** (30 pts) - Income vs expenses
* **FOIR Risk** (25 pts) - Fixed Obligation to Income Ratio
* **Expense Ratio Risk** (20 pts) - Expense to income ratio
* **Salary Stability Risk** (15 pts) - Income consistency
* **Banking Discipline Risk** (10 pts) - Negative balance days, EMI bounces

### Decision Matrix
* **0-20**: Auto-Approve (10-12% interest)
* **21-40**: Approve (13-15% interest)
* **41-60**: Borderline (16-18% interest)
* **61-75**: High Risk (Manual Review)
* **>75**: Reject

---

## 📁 Project Structure

```
Interview/
│
├── flask backend/              # Backend API (Flask)
│   ├── app.py                  # Main Flask application
│   ├── data_analysis/          # Feature extraction & risk scoring
│   │   ├── feature_extractor.py
│   │   ├── loan_eligibility.py
│   │   └── risk_scorer.py      # Risk scoring system (0-100)
│   ├── data/                   # PDF processing
│   │   └── pdf_to_csv_converter.py
│   ├── requirements.txt        # Python dependencies
│   └── RISK_SCORING_SYSTEM.md  # Risk scoring documentation
│
├── Flutter_app/
│   └── interview/              # Flutter frontend application
│       ├── lib/
│       │   ├── main.dart       # App entry point
│       │   ├── models/         # Data models
│       │   ├── services/       # API & Auth services
│       │   └── screens/        # UI screens
│       │       ├── login_screen.dart
│       │       └── loan_prediction_screen.dart
│       └── pubspec.yaml        # Flutter dependencies
│
└── README.md                   # This file
```

---

## 🛠 Tech Stack

### Backend
* **Python 3.8+**
* **Flask** - REST API framework
* **Pandas, NumPy** - Data processing
* **pdfplumber** - PDF parsing
* **Scikit-learn** - Machine learning (optional)

### Frontend
* **Flutter** - Cross-platform mobile & web
* **Firebase Authentication** - User authentication
* **HTTP** - API communication

### Features
* **Rule-Based Risk Scoring** - Production-ready scoring system
* **PDF Processing** - ICICI bank statement parsing
* **Dynamic Loan Affordability** - Tenure-based calculations
* **Real-time Predictions** - Instant risk assessment

---

## 🚀 Quick Start

### Prerequisites
* Python 3.8 or higher
* Flutter SDK (latest stable version)
* Git

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd "flask backend"
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Flask server:**
   ```bash
   python app.py
   ```
   The API will be available at `http://localhost:5000`

### Frontend Setup

1. **Navigate to Flutter app directory:**
   ```bash
   cd Flutter_app/interview
   ```

2. **Install Flutter dependencies:**
   ```bash
   flutter pub get
   ```

3. **Configure Firebase** (if using authentication):
   - Follow instructions in `FIREBASE_SETUP.md`
   - Add your `google-services.json` file

4. **Update API endpoint** (if needed):
   - Edit `lib/services/api_service.dart`
   - Default: `http://localhost:5000`

5. **Run the Flutter app:**
   ```bash
   # For web
   flutter run -d chrome

   # For Android
   flutter run -d android

   # For iOS
   flutter run -d ios
   ```

---

## 📡 API Endpoints

### Base URL
```
http://localhost:5000
```

### `/health`
**GET** - Health check endpoint

**Response:**
```json
{
  "status": "healthy"
}
```

### `/upload-pdf`
**POST** - Upload PDF bank statement and get prediction

**Request:**
- Form data: `file` (PDF file)
- Optional: `customer_id`, `dob`, `gender`, `location`
- Optional: `use_ml` (true/false) - Use ML prediction instead of rules

**Response:**
```json
{
  "prediction": "YES",
  "confidence": 0.8,
  "score": 8,
  "max_score": 10,
  "risk_assessment": {
    "risk_score": 25.5,
    "risk_level": "Low Risk",
    "decision": "Approve",
    "interest_range": "13-15%",
    "max_affordable_emi": 15000,
    "max_loan_amount": 540000,
    "risk_breakdown": {
      "surplus_risk": 10,
      "foir_risk": 0,
      "expense_risk": 5,
      "salary_risk": 5,
      "discipline_risk": 5.5
    }
  },
  "financial_summary": {
    "avg_monthly_income": 50000,
    "avg_monthly_expense": 30000,
    "avg_monthly_savings": 20000
  }
}
```

---

## 📊 Risk Scoring System

The system uses a comprehensive rule-based risk scoring algorithm (0-100) with the following components:

### Risk Components & Weights

| Component | Weight | Description |
|-----------|--------|-------------|
| Surplus Ratio | 30 pts | Monthly surplus / Monthly income |
| FOIR | 25 pts | Fixed Obligation to Income Ratio |
| Expense Ratio | 20 pts | Monthly expense / Monthly income |
| Salary Stability | 15 pts | Consistency of salary credits |
| Banking Discipline | 10 pts | Negative balance days, EMI bounces |

### Detailed Documentation
* See `flask backend/RISK_SCORING_SYSTEM.md` for complete risk scoring logic
* See `flask backend/RISK_CALCULATIONS.md` for detailed formulas
* See `flask backend/RISK_FORMULAS_QUICK_REFERENCE.md` for quick reference

---

## 🔐 Security & Privacy

* No raw bank data is stored permanently
* PDF files are processed and deleted after analysis
* Designed for explainability and transparency
* Suitable for regulated financial environments
* API keys and sensitive data stored in `.env` (not committed to git)

---

## 📝 Documentation

* **RUN_INSTRUCTIONS.md** - Step-by-step setup guide
* **flask backend/API_DOCUMENTATION.md** - Complete API reference
* **flask backend/RISK_SCORING_SYSTEM.md** - Risk scoring details
* **Flutter_app/interview/FIREBASE_SETUP.md** - Firebase configuration

---

## 🧪 Testing

### Backend Testing
```bash
cd "flask backend"
python -m pytest tests/
```

### Frontend Testing
```bash
cd Flutter_app/interview
flutter test
```

---

## 📈 Future Enhancements

* ✅ Rule-based risk scoring (Implemented)
* ✅ PDF processing (Implemented)
* ✅ Dynamic loan affordability (Implemented)
* 🔄 Machine Learning integration (In progress)
* 🔄 SHAP explainability for ML models
* 🔄 Credit bureau integration
* 🔄 Multi-bank PDF format support
* 🔄 Real-time dashboard
* 🔄 Batch processing API

---

## 🎯 Use Cases

* Bank loan approval systems
* Fintech credit risk assessment
* SME lending platforms
* Digital lending apps
* Automated loan underwriting
* Personal loan eligibility checks

---

## 👨‍💻 Author

**Eswar Kumar Markapuram**
- B.Tech CSE | AI & ML Enthusiast
- Interested in FinTech, GenAI & Real-world ML systems

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## ⭐ Contributing

Feel free to fork this repository, raise issues, or submit pull requests.

### Contributing Guidelines

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 🙏 Acknowledgments

* Thanks to the open-source community for amazing tools and libraries
* Financial data processing libraries
* Flutter and Flask communities

---

**Made with ❤️ for the FinTech community**
