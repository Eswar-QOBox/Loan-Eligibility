# Running Flask Server + Flutter Web App

## Step 1: Start Flask Backend Server

Open a terminal and run:

```bash
cd "e:\Interview\flask backend"
python app.py
```

You should see:
```
Starting Loan Eligibility Prediction API on port 5000
API Documentation:
   - Health Check: GET /health
   - Predict: POST /predict
   - Upload PDF: POST /upload-pdf (Main endpoint for PDF bank statements)
   - Extract Features: POST /extract-features
   - Batch Predict: POST /batch-predict
 * Running on http://0.0.0.0:5000
```

## Step 2: Run Flutter Web App

Open a **NEW** terminal and run:

```bash
cd "e:\Interview\Flutter_app\interview"
flutter run -d chrome
```

Or if you want to specify a port:

```bash
flutter run -d chrome --web-port=8080
```

## Step 3: Test the Application

1. **Login**: Use the login screen to authenticate (or create a new account)
2. **Upload PDF**: Click "Select PDF File" and choose your ICICI bank statement PDF
3. **View Results**: The app will process the PDF and display:
   - Eligibility status (YES/NO)
   - Score breakdown (X/10)
   - Rule-by-rule assessment
   - Financial summary
   - Detailed explanations
   - Recommendations

## Troubleshooting

### Flask Server Not Starting
- Make sure port 5000 is not already in use
- Check if all dependencies are installed: `pip install -r requirements.txt`

### Flutter Web Not Connecting to Flask
- Verify Flask server is running on `http://localhost:5000`
- Check browser console for CORS errors
- Make sure `baseUrl` in `api_service.dart` is set to `http://localhost:5000`

### CORS Issues
- Flask already has CORS enabled via `flask_cors`
- If issues persist, check Flask server logs

### PDF Upload Fails
- Make sure the PDF is a valid ICICI bank statement
- Check Flask server logs for error messages
- Verify PDF file size is reasonable (< 10MB)

## API Endpoints

- **Health Check**: `GET http://localhost:5000/health`
- **Upload PDF**: `POST http://localhost:5000/upload-pdf`
  - Form data: `file` (PDF file)
  - Optional: `customer_id`, `dob`, `gender`, `location`

## Notes

- Flask server runs on port 5000 by default
- Flutter web runs on port 8080 by default (or random port)
- Both can run simultaneously
- Make sure both terminals stay open while testing

