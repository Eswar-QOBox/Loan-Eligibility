# 🏦 AI-Powered Loan Repayment Prediction & Risk Summary System

## 📌 Overview

This application predicts whether a customer is likely to **repay a loan on time (YES / NO)** using machine learning models trained on financial and banking data.
In addition, it generates a **human-readable risk assessment summary** using a Large Language Model (LLM) based on the prediction and bank statement insights.

The system is designed to assist **banks and financial institutions** in making faster, more transparent, and explainable loan decisions.

---

## 🚀 Features

* ✅ Loan repayment prediction (YES / NO)
* 📊 Probability/confidence score for prediction
* 🧠 AI-generated risk summary for bank officers
* 📄 Bank statement analysis (PDF / CSV)
* 🔍 Explainable decision-making
* 🌐 API-based architecture (easy integration with mobile/web apps)

---

## 📁 Project Structure

```
Interview/
│
├── flask backend/              # Backend API (Flask/FastAPI)
│   ├── app.py                  # Main Flask application
│   ├── models/                 # ML model files
│   │   ├── loan_predictor.pkl  # Trained model
│   │   └── feature_processor.pkl
│   ├── services/               # Business logic
│   │   ├── ml_service.py       # ML prediction service
│   │   ├── llm_service.py      # LLM risk summary service
│   │   └── statement_parser.py # Bank statement parser
│   ├── utils/                  # Utility functions
│   │   └── feature_extractor.py
│   ├── requirements.txt        # Python dependencies
│   └── .env                    # Environment variables
│
├── Flutter_app/
│   └── interview/              # Flutter frontend application
│       ├── lib/
│       │   ├── main.dart       # App entry point
│       │   ├── models/         # Data models
│       │   ├── services/       # API services
│       │   ├── screens/        # UI screens
│       │   └── widgets/        # Reusable widgets
│       ├── pubspec.yaml        # Flutter dependencies
│       └── README.md
│
└── README.md                   # This file
```

---

## 🧩 System Architecture

```
Frontend (Flutter / Web)
        |
        | REST API
        v
Backend (Flask / FastAPI)
        |
        ├── Machine Learning Model (Loan Prediction)
        |
        └── LLM (Risk Summary Generation)
```

---

## 🧠 Machine Learning Model (Loan Prediction)

### 🎯 Task

Binary Classification

* **YES** → Customer likely to repay loan on time
* **NO** → Customer likely to default or delay

### 📊 Input Features (Examples)

* Monthly income
* Monthly expenses
* Expense-to-income ratio
* EMI obligations
* Average bank balance
* Transaction consistency
* Missed payment history
* Loan amount vs salary ratio

### 🛠 Models Used

* Logistic Regression (baseline)
* Random Forest
* LightGBM / XGBoost (recommended)
* CatBoost (for categorical features)

### 📤 Output

```json
{
  "prediction": "YES",
  "confidence": 0.87
}
```

---

## 🤖 AI Risk Summary Generation (LLM)

Instead of training a text model, a **prompt-based LLM approach** is used.

### 🧾 Inputs to LLM

* Loan prediction result (YES / NO)
* Prediction confidence
* Extracted financial indicators
* Bank statement insights

### 📝 Output Example

> "The customer demonstrates a stable income pattern with controlled expenses and manageable EMI obligations. The consistent bank balance and absence of missed payments indicate a low risk of loan default."

---

## 📄 Bank Statement Processing

### Supported Formats

* PDF
* CSV

### Tools Used

* `pdfplumber` / `Tabula` / `Camelot` (PDF parsing)
* `pandas` (CSV & data processing)

### Key Processing Steps

1. Extract transactions
2. Identify salary & EMI transactions
3. Calculate monthly trends
4. Generate ML-ready features

---

## 🛠 Tech Stack

### Backend

* Python 3.8+
* Flask / FastAPI
* Scikit-learn
* LightGBM / XGBoost
* Pandas, NumPy

### AI / LLM

* OpenAI / Gemini / Claude API
  *(or open-source models like LLaMA-3, Mistral)*

### Frontend

* Flutter (Mobile & Web)
* Dart

### Deployment

* Docker
* AWS / GCP / Azure
* REST API based integration

---

## 🚀 Setup Instructions

### Prerequisites

* Python 3.8 or higher
* Flutter SDK (latest stable version)
* Git
* (Optional) Docker for containerized deployment

---

### Backend Setup (Flask)

1. **Navigate to backend directory:**
   ```bash
   cd "flask backend"
   ```

2. **Create virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create `.env` file:**
   ```env
   FLASK_APP=app.py
   FLASK_ENV=development
   SECRET_KEY=your-secret-key-here
   LLM_API_KEY=your-llm-api-key
   LLM_PROVIDER=openai  # or 'gemini', 'claude'
   MODEL_PATH=models/loan_predictor.pkl
   ```

5. **Run the Flask server:**
   ```bash
   flask run
   # or
   python app.py
   ```

   The API will be available at `http://localhost:5000`

---

### Frontend Setup (Flutter)

1. **Navigate to Flutter app directory:**
   ```bash
   cd Flutter_app/interview
   ```

2. **Install Flutter dependencies:**
   ```bash
   flutter pub get
   ```

3. **Update API endpoint** (if needed):
   - Edit `lib/services/api_service.dart` to point to your backend URL
   - Default: `http://localhost:5000` (for development)
   - For mobile: Use your machine's IP address (e.g., `http://192.168.1.100:5000`)

4. **Run the Flutter app:**
   ```bash
   # For web
   flutter run -d chrome

   # For Android
   flutter run -d android

   # For iOS
   flutter run -d ios
   ```

---

### Docker Setup (Optional)

1. **Build and run backend:**
   ```bash
   cd "flask backend"
   docker build -t loan-prediction-api .
   docker run -p 5000:5000 loan-prediction-api
   ```

2. **Build and run frontend:**
   ```bash
   cd Flutter_app/interview
   flutter build web
   # Serve using any web server or Docker
   ```

---

## 📡 API Endpoints

### Base URL
```
http://localhost:5000
```

### `/predict`

**POST** - Predict loan repayment likelihood

**Request:**
```json
{
  "bank_data": {
    "monthly_income": 50000,
    "monthly_expenses": 30000,
    "emi_obligations": 10000,
    "avg_balance": 50000,
    "transaction_count": 45
  },
  "customer_profile": {
    "age": 35,
    "employment_status": "employed",
    "loan_amount": 500000
  },
  "bank_statement": "base64_encoded_pdf_or_csv"
}
```

**Response:**
```json
{
  "prediction": "YES",
  "confidence": 0.87,
  "summary": "Customer shows stable income and low default risk. Monthly expenses are well within income limits, and EMI obligations are manageable.",
  "features": {
    "expense_to_income_ratio": 0.6,
    "emi_to_income_ratio": 0.2
  }
}
```

### `/health`

**GET** - Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

---

## 🔐 Security & Ethics

* No raw bank data is stored permanently
* Designed for explainability and transparency
* Can be extended with fairness and bias checks
* Suitable for regulated financial environments
* API keys and sensitive data stored in `.env` (not committed to git)

---

## 🧪 Testing

### Backend Testing
```bash
cd "flask backend"
pytest tests/
```

### Frontend Testing
```bash
cd Flutter_app/interview
flutter test
```

---

## 📈 Future Enhancements

* Credit score integration
* Time-series transaction modeling
* SHAP-based explainability
* Multilingual summaries
* Dashboard for bank officers
* Fraud detection module
* Real-time prediction API
* Batch processing for multiple customers

---

## 🎯 Use Cases

* Bank loan approval systems
* Fintech credit risk assessment
* SME lending platforms
* Digital lending apps
* Automated loan underwriting

---

## 📝 Development Notes

### Adding New Features

1. **ML Model Updates:**
   - Train new model in `models/` directory
   - Update `services/ml_service.py` to load new model
   - Test with sample data

2. **New API Endpoints:**
   - Add routes in `app.py`
   - Implement business logic in `services/`
   - Update API documentation

3. **Frontend Features:**
   - Create new screens in `lib/screens/`
   - Add API calls in `lib/services/`
   - Update UI components in `lib/widgets/`

---

## 🐛 Troubleshooting

### Backend Issues

* **Port already in use:** Change port in `app.py` or use `flask run --port 5001`
* **Model not found:** Ensure model file exists in `models/` directory
* **LLM API errors:** Check API key in `.env` file

### Frontend Issues

* **API connection failed:** 
  - Check backend is running
  - Verify API URL in `api_service.dart`
  - For mobile, use IP address instead of `localhost`
* **Dependencies not found:** Run `flutter pub get`

---

## 👨‍💻 Author

**Eswar Kumar Markapuram**
B.Tech CSE | AI & ML Enthusiast
Interested in FinTech, GenAI & Real-world ML systems

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## ⭐ Contribution

Feel free to fork this repository, raise issues, or submit pull requests.

### Contributing Guidelines

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📚 Additional Resources

* [Flask Documentation](https://flask.palletsprojects.com/)
* [Flutter Documentation](https://docs.flutter.dev/)
* [Scikit-learn Documentation](https://scikit-learn.org/)
* [LightGBM Documentation](https://lightgbm.readthedocs.io/)

---

## 🙏 Acknowledgments

* Thanks to the open-source community for amazing tools and libraries
* Financial data processing libraries
* ML and LLM model providers

---

**Made with ❤️ for the FinTech community**

