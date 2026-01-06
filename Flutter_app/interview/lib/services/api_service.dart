import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/loan_prediction.dart';

/// API Service for Loan Eligibility Prediction
class ApiService {
  // Update this with your Flask server URL
  // For local development: http://localhost:5000
  // For mobile testing: http://YOUR_IP_ADDRESS:5000 (e.g., http://192.168.1.100:5000)
  static const String baseUrl = 'http://localhost:5000';

  /// Check if API server is healthy
  static Future<bool> healthCheck() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/health'),
        headers: {'Content-Type': 'application/json'},
      );
      return response.statusCode == 200;
    } catch (e) {
      print('Health check failed: $e');
      return false;
    }
  }

  /// Predict loan eligibility from CSV file path
  static Future<LoanPredictionResponse> predictFromCsv({
    required String csvFilePath,
    String? customerId,
  }) async {
    try {
      final request = LoanPredictionRequest(
        csvFilePath: csvFilePath,
        customerId: customerId,
      );

      final response = await http.post(
        Uri.parse('$baseUrl/predict'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(request.toJson()),
      );

      if (response.statusCode == 200) {
        final jsonData = jsonDecode(response.body);
        return LoanPredictionResponse.fromJson(jsonData);
      } else {
        final errorData = jsonDecode(response.body);
        throw Exception(errorData['error'] ?? 'Prediction failed');
      }
    } catch (e) {
      throw Exception('API Error: $e');
    }
  }

  /// Predict loan eligibility from transaction list
  static Future<LoanPredictionResponse> predictFromTransactions({
    required String customerId,
    required List<Transaction> transactions,
    required CustomerInfo customerInfo,
  }) async {
    try {
      final request = LoanPredictionRequest(
        customerId: customerId,
        transactions: transactions,
        customerInfo: customerInfo,
      );

      final response = await http.post(
        Uri.parse('$baseUrl/predict'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(request.toJson()),
      );

      if (response.statusCode == 200) {
        final jsonData = jsonDecode(response.body);
        return LoanPredictionResponse.fromJson(jsonData);
      } else {
        final errorData = jsonDecode(response.body);
        throw Exception(errorData['error'] ?? 'Prediction failed');
      }
    } catch (e) {
      throw Exception('API Error: $e');
    }
  }

  /// Upload PDF bank statement and get prediction
  static Future<LoanPredictionResponse> uploadPdf({
    required String filePath,
    String? customerId,
    String? dob,
    String? gender,
    String? location,
    bool useML = false,
  }) async {
    try {
      final request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/upload-pdf'),
      );

      request.files.add(
        await http.MultipartFile.fromPath('file', filePath),
      );

      // Add optional customer info
      if (customerId != null) request.fields['customer_id'] = customerId;
      if (dob != null) request.fields['dob'] = dob;
      if (gender != null) request.fields['gender'] = gender;
      if (location != null) request.fields['location'] = location;

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        final jsonData = jsonDecode(response.body);
        return LoanPredictionResponse.fromJson(jsonData);
      } else {
        final errorData = jsonDecode(response.body);
        throw Exception(errorData['error'] ?? 'PDF upload failed');
      }
    } catch (e) {
      throw Exception('PDF Upload Error: $e');
    }
  }

  /// Upload PDF file bytes (for web)
  static Future<LoanPredictionResponse> uploadPdfBytes({
    required List<int> fileBytes,
    required String fileName,
    String? customerId,
    String? dob,
    String? gender,
    String? location,
    bool useML = false,
  }) async {
    try {
      final request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/upload-pdf'),
      );

      request.files.add(
        http.MultipartFile.fromBytes(
          'file',
          fileBytes,
          filename: fileName,
        ),
      );

      // Add optional customer info
      if (customerId != null) request.fields['customer_id'] = customerId;
      if (dob != null) request.fields['dob'] = dob;
      if (gender != null) request.fields['gender'] = gender;
      if (location != null) request.fields['location'] = location;

      final streamedResponse = await request.send();
      final response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        final jsonData = jsonDecode(response.body);
        return LoanPredictionResponse.fromJson(jsonData);
      } else {
        final errorData = jsonDecode(response.body);
        throw Exception(errorData['error'] ?? 'PDF upload failed');
      }
    } catch (e) {
      throw Exception('PDF Upload Error: $e');
    }
  }

  /// Batch predict for multiple customers
  static Future<Map<String, dynamic>> batchPredict({
    required String csvFilePath,
    List<String>? customerIds,
  }) async {
    try {
      final requestBody = {
        'csv_file_path': csvFilePath,
        if (customerIds != null) 'customer_ids': customerIds,
      };

      final response = await http.post(
        Uri.parse('$baseUrl/batch-predict'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(requestBody),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        final errorData = jsonDecode(response.body);
        throw Exception(errorData['error'] ?? 'Batch prediction failed');
      }
    } catch (e) {
      throw Exception('Batch Prediction Error: $e');
    }
  }
}

