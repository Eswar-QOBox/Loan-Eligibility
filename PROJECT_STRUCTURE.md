# 📁 Project Structure

## Complete Folder Structure

```
Interview/
│
├── README.md                          # Main project documentation
│
├── flask backend/                     # Flask Backend API
│   ├── app.py                         # Main Flask application (API server)
│   ├── requirements.txt               # Python dependencies
│   ├── test_api.py                    # API testing script
│   ├── API_DOCUMENTATION.md           # API endpoint documentation
│   │
│   └── data_analysis/                 # Data analysis & feature extraction
│       ├── __init__.py                # Module initialization
│       ├── feature_extractor.py       # Extract features from transactions
│       ├── loan_eligibility.py        # Rule-based loan eligibility labeling
│       ├── process_loan_data.py       # Main processing script
│       ├── USAGE_EXAMPLE.py           # Usage examples
│       └── README.md                  # Data analysis module docs
│
└── Flutter_app/                       # Flutter Frontend Application
    └── interview/                     # Flutter project
        ├── lib/
        │   └── main.dart              # Flutter app entry point
        ├── pubspec.yaml               # Flutter dependencies
        ├── README.md                  # Flutter app docs
        │
        ├── android/                   # Android platform files
        ├── ios/                       # iOS platform files
        ├── web/                       # Web platform files
        ├── windows/                   # Windows platform files
        ├── linux/                    # Linux platform files
        ├── macos/                    # macOS platform files
        └── test/                      # Flutter tests
```

---

## 📂 Key Directories Explained

### `flask backend/`
**Purpose**: Backend API server for loan eligibility prediction

**Key Files**:
- `app.py` - Flask REST API with 5 endpoints:
  - `GET /health` - Health check
  - `POST /predict` - Predict loan eligibility
  - `POST /extract-features` - Extract financial features
  - `POST /batch-predict` - Batch processing
  - `POST /upload-csv` - Upload and process CSV files

### `flask backend/data_analysis/`
**Purpose**: Core business logic for feature extraction and loan eligibility

**Key Modules**:
- `feature_extractor.py` - Extracts monthly aggregates (income, expense, savings, etc.)
- `loan_eligibility.py` - Rule-based scoring system (10 points)
- `process_loan_data.py` - Complete pipeline script

### `Flutter_app/interview/`
**Purpose**: Mobile/Web frontend application

**Key Files**:
- `lib/main.dart` - Flutter app entry point
- `pubspec.yaml` - Flutter dependencies

---

## 🔄 Data Flow

```
Bank Transactions CSV
        ↓
[Feature Extractor]
        ↓
Customer Features (monthly aggregates)
        ↓
[Loan Eligibility Labeler]
        ↓
YES/NO Labels + Scores
        ↓
Flask API (/predict)
        ↓
Flutter App (UI)
```

---

## 🚀 Quick Start

### Backend
```bash
cd "flask backend"
pip install -r requirements.txt
python app.py
```

### Frontend
```bash
cd Flutter_app/interview
flutter pub get
flutter run
```

---

## 📝 Notes

- **Rule-Based System**: Currently using rule-based labeling (not ML)
- **Future ML**: Can train ML models using labeled dataset
- **API Ready**: Flask server ready for Flutter app integration

