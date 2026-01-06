import 'package:flutter/material.dart';
import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:file_picker/file_picker.dart';
import 'dart:io';
import '../services/api_service.dart';
import '../services/auth_service.dart';
import '../models/loan_prediction.dart';

/// Main Screen for Loan Eligibility Prediction from PDF
class LoanPredictionScreen extends StatefulWidget {
  const LoanPredictionScreen({super.key});

  @override
  State<LoanPredictionScreen> createState() => _LoanPredictionScreenState();
}

class _LoanPredictionScreenState extends State<LoanPredictionScreen> {
  // Customer info controllers (optional)
  final TextEditingController _customerIdController = TextEditingController();
  final TextEditingController _dobController = TextEditingController();
  final TextEditingController _genderController = TextEditingController();
  final TextEditingController _locationController = TextEditingController();
  
  // State variables
  LoanPredictionResponse? _prediction;
  bool _isLoading = false;
  String? _errorMessage;
  bool _isApiHealthy = false;
  File? _selectedFile;
  List<int>? _selectedFileBytes; // For web file upload
  String? _selectedFileName; // For web file upload
  int _selectedTenureMonths = 36; // Default loan tenure in months
  bool _useMLPrediction = false; // Toggle for ML vs rule-based prediction

  @override
  void initState() {
    super.initState();
    _checkApiHealth();
  }

  Future<void> _checkApiHealth() async {
    final isHealthy = await ApiService.healthCheck();
    setState(() {
      _isApiHealthy = isHealthy;
    });
  }

  Future<void> _pickPdfFile() async {
    try {
      FilePickerResult? result = await FilePicker.platform.pickFiles(
        type: FileType.custom,
        allowedExtensions: ['pdf'],
        dialogTitle: 'Select Bank Statement PDF',
      );

      if (result != null) {
        final file = result.files.single;
        
        if (kIsWeb) {
          // Web: use bytes and file name
          if (file.bytes != null) {
            setState(() {
              _selectedFileBytes = file.bytes;
              _selectedFileName = file.name;
              _selectedFile = null;
            });
            
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(
                content: Text('PDF selected: ${file.name} (${(file.bytes!.length / 1024).toStringAsFixed(2)} KB)'),
                backgroundColor: Colors.green,
                duration: const Duration(seconds: 2),
              ),
            );
          }
        } else {
          // Mobile/Desktop: path is available
          if (file.path != null) {
            setState(() {
              _selectedFile = File(file.path!);
              _selectedFileBytes = null;
              _selectedFileName = null;
            });
            
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(
                content: Text('PDF selected: ${file.name}'),
                backgroundColor: Colors.green,
                duration: const Duration(seconds: 2),
              ),
            );
          }
        }
      }
    } catch (e) {
      setState(() {
        _errorMessage = 'Error picking PDF file: $e';
      });
    }
  }

  Future<void> _uploadAndPredict() async {
    if ((_selectedFile == null && _selectedFileBytes == null)) {
      setState(() {
        _errorMessage = 'Please select a PDF file first';
      });
      return;
    }

    setState(() {
      _isLoading = true;
      _errorMessage = null;
      _prediction = null;
    });

    try {
      if (kIsWeb) {
        // Web: Upload file bytes
        if (_selectedFileBytes != null && _selectedFileName != null) {
          final prediction = await ApiService.uploadPdfBytes(
            fileBytes: _selectedFileBytes!,
            fileName: _selectedFileName!,
            customerId: _customerIdController.text.isEmpty ? null : _customerIdController.text,
            dob: _dobController.text.isEmpty ? null : _dobController.text,
            gender: _genderController.text.isEmpty ? null : _genderController.text,
            location: _locationController.text.isEmpty ? null : _locationController.text,
            useML: _useMLPrediction,
          );
          
          setState(() {
            _prediction = prediction;
            _isLoading = false;
          });
        } else {
          setState(() {
            _errorMessage = 'Please select a PDF file first';
            _isLoading = false;
          });
        }
      } else {
        // Mobile/Desktop: Upload file
        if (_selectedFile != null) {
          final prediction = await ApiService.uploadPdf(
            filePath: _selectedFile!.path,
            customerId: _customerIdController.text.isEmpty ? null : _customerIdController.text,
            dob: _dobController.text.isEmpty ? null : _dobController.text,
            gender: _genderController.text.isEmpty ? null : _genderController.text,
            location: _locationController.text.isEmpty ? null : _locationController.text,
            useML: _useMLPrediction,
          );
          
          setState(() {
            _prediction = prediction;
            _isLoading = false;
          });
        } else {
          setState(() {
            _errorMessage = 'Please select a PDF file first';
            _isLoading = false;
          });
        }
      }
    } catch (e) {
      setState(() {
        _errorMessage = e.toString();
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Loan Eligibility Prediction'),
        backgroundColor: Colors.blue.shade700,
        foregroundColor: Colors.white,
        elevation: 0,
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            tooltip: 'Logout',
            onPressed: () async {
              try {
                final authService = AuthService();
                await authService.signOut();
              } catch (e) {
                if (mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    SnackBar(
                      content: Text('Error signing out: $e'),
                      backgroundColor: Colors.red,
                    ),
                  );
                }
              }
            },
          ),
        ],
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            // API Status
            _buildApiStatusCard(),
            const SizedBox(height: 20),

            // PDF Upload Section
            _buildPdfUploadSection(),

            // Error Message
            if (_errorMessage != null) _buildErrorMessage(),

            // Prediction Results
            if (_prediction != null) _buildPredictionCard(_prediction!),
          ],
        ),
      ),
    );
  }

  Widget _buildApiStatusCard() {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      color: _isApiHealthy ? Colors.green.shade50 : Colors.red.shade50,
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Row(
          children: [
            Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: _isApiHealthy ? Colors.green.shade100 : Colors.red.shade100,
                shape: BoxShape.circle,
              ),
              child: Icon(
                _isApiHealthy ? Icons.check_circle : Icons.error,
                color: _isApiHealthy ? Colors.green.shade700 : Colors.red.shade700,
                size: 24,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    _isApiHealthy ? 'API Server Connected' : 'API Server Offline',
                    style: TextStyle(
                      fontWeight: FontWeight.bold,
                      fontSize: 16,
                      color: _isApiHealthy ? Colors.green.shade700 : Colors.red.shade700,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    _isApiHealthy ? 'Ready to process PDF statements' : 'Please check server connection',
                    style: TextStyle(
                      fontSize: 12,
                      color: _isApiHealthy ? Colors.green.shade600 : Colors.red.shade600,
                    ),
                  ),
                ],
              ),
            ),
            IconButton(
              onPressed: _checkApiHealth,
              icon: const Icon(Icons.refresh),
              tooltip: 'Refresh',
              color: _isApiHealthy ? Colors.green.shade700 : Colors.red.shade700,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPdfUploadSection() {
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: Colors.blue.shade50,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(
                    Icons.picture_as_pdf,
                    color: Colors.blue.shade700,
                  ),
                ),
                const SizedBox(width: 12),
                const Text(
                  'Upload Bank Statement PDF',
                  style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
                ),
              ],
            ),
            const SizedBox(height: 20),
            
            // PDF File Picker Button
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: _pickPdfFile,
                icon: const Icon(Icons.upload_file, size: 24),
                label: const Text(
                  'Select PDF File',
                  style: TextStyle(fontSize: 16),
                ),
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 16),
                  backgroundColor: Colors.blue.shade700,
                  foregroundColor: Colors.white,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  elevation: 2,
                ),
              ),
            ),
            const SizedBox(height: 16),
            
            // Selected File Display
            if (_selectedFile != null || (_selectedFileName != null && kIsWeb))
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.green.shade50,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(color: Colors.green.shade200),
                ),
                child: Row(
                  children: [
                    const Icon(Icons.check_circle, color: Colors.green),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        kIsWeb 
                            ? _selectedFileName ?? ''
                            : (_selectedFile?.path ?? ''),
                        style: const TextStyle(fontSize: 12),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                    IconButton(
                      icon: const Icon(Icons.close, size: 18),
                      onPressed: () {
                        setState(() {
                          _selectedFile = null;
                          _selectedFileBytes = null;
                          _selectedFileName = null;
                        });
                      },
                    ),
                  ],
                ),
              ),
            
            const SizedBox(height: 24),
            
            // Optional Customer Information
            ExpansionTile(
              title: const Text(
                'Customer Information (Optional)',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
              children: [
                const SizedBox(height: 8),
                TextField(
                  controller: _customerIdController,
                  decoration: InputDecoration(
                    labelText: 'Customer ID',
                    hintText: 'Leave empty for auto-generated',
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    filled: true,
                    fillColor: Colors.grey.shade50,
                    prefixIcon: const Icon(Icons.person),
                  ),
                ),
                const SizedBox(height: 12),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        controller: _dobController,
                        decoration: InputDecoration(
                          labelText: 'Date of Birth',
                          hintText: 'DD/MM/YYYY',
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                          filled: true,
                          fillColor: Colors.grey.shade50,
                          prefixIcon: const Icon(Icons.calendar_today),
                        ),
                      ),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: TextField(
                        controller: _genderController,
                        decoration: InputDecoration(
                          labelText: 'Gender',
                          hintText: 'M or F',
                          border: OutlineInputBorder(
                            borderRadius: BorderRadius.circular(12),
                          ),
                          filled: true,
                          fillColor: Colors.grey.shade50,
                          prefixIcon: const Icon(Icons.person_outline),
                        ),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _locationController,
                  decoration: InputDecoration(
                    labelText: 'Location',
                    hintText: 'e.g., MUMBAI',
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                    filled: true,
                    fillColor: Colors.grey.shade50,
                    prefixIcon: const Icon(Icons.location_city),
                  ),
                ),
                const SizedBox(height: 8),
              ],
            ),
            
                const SizedBox(height: 20),
            
            // ML Prediction Toggle
            Card(
              elevation: 2,
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(12),
              ),
              child: Padding(
                padding: const EdgeInsets.all(16),
                child: Row(
                  children: [
                    Icon(
                      _useMLPrediction ? Icons.psychology : Icons.rule,
                      color: _useMLPrediction ? Colors.purple : Colors.teal,
                      size: 24,
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            _useMLPrediction ? 'ML Prediction' : 'Rule-Based Prediction',
                            style: const TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w600,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            _useMLPrediction
                                ? 'Using trained ML model for prediction'
                                : 'Using rule-based scoring system',
                            style: TextStyle(
                              fontSize: 12,
                              color: Colors.grey.shade600,
                            ),
                          ),
                        ],
                      ),
                    ),
                    Switch(
                      value: _useMLPrediction,
                      onChanged: (value) {
                        setState(() {
                          _useMLPrediction = value;
                        });
                      },
                      activeColor: Colors.purple,
                    ),
                  ],
                ),
              ),
            ),
            
            const SizedBox(height: 20),
            
            // Predict Button
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: (_selectedFile == null && _selectedFileBytes == null) || _isLoading ? null : _uploadAndPredict,
                icon: _isLoading
                    ? const SizedBox(
                        width: 24,
                        height: 24,
                        child: CircularProgressIndicator(
                          strokeWidth: 2,
                          valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                        ),
                      )
                    : const Icon(Icons.analytics, size: 24),
                label: Text(
                  _isLoading ? 'Processing PDF...' : 'Analyze & Predict',
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
                ),
                style: ElevatedButton.styleFrom(
                  padding: const EdgeInsets.symmetric(vertical: 18),
                  backgroundColor: Colors.blue.shade700,
                  foregroundColor: Colors.white,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                  elevation: 3,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildErrorMessage() {
    return Card(
      color: Colors.red.shade50,
      margin: const EdgeInsets.only(top: 16),
      child: Padding(
        padding: const EdgeInsets.all(12.0),
        child: Row(
          children: [
            const Icon(Icons.error, color: Colors.red),
            const SizedBox(width: 8),
            Expanded(
              child: Text(
                _errorMessage!,
                style: const TextStyle(color: Colors.red),
              ),
            ),
            IconButton(
              icon: const Icon(Icons.close, size: 20),
              onPressed: () {
                setState(() => _errorMessage = null);
              },
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPredictionCard(LoanPredictionResponse prediction) {
    return Card(
      elevation: 6,
      margin: const EdgeInsets.only(top: 20),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      child: Container(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(16),
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              Colors.white,
              prediction.isEligible 
                  ? Colors.green.shade50 
                  : Colors.orange.shade50,
            ],
          ),
        ),
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Prediction Header with Icon
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: prediction.isEligible
                          ? Colors.green.shade100
                          : Colors.orange.shade100,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      prediction.isEligible 
                          ? Icons.check_circle 
                          : Icons.warning,
                      color: prediction.isEligible 
                          ? Colors.green.shade700 
                          : Colors.orange.shade700,
                      size: 28,
                    ),
                  ),
                  const SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Loan Eligibility',
                          style: TextStyle(
                            fontSize: 14,
                            color: Colors.grey.shade600,
                            fontWeight: FontWeight.w500,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          prediction.prediction,
                          style: TextStyle(
                            fontSize: 24,
                            fontWeight: FontWeight.bold,
                            color: prediction.isEligible 
                                ? Colors.green.shade700 
                                : Colors.orange.shade700,
                          ),
                        ),
                      ],
                    ),
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 16,
                      vertical: 10,
                    ),
                    decoration: BoxDecoration(
                      color: prediction.isEligible
                          ? Colors.green.shade100
                          : Colors.orange.shade100,
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(
                        color: prediction.isEligible
                            ? Colors.green.shade300
                            : Colors.orange.shade300,
                        width: 1.5,
                      ),
                    ),
                    child: Column(
                      children: [
                        Text(
                          '${prediction.score}/${prediction.maxScore}',
                          style: TextStyle(
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                            color: prediction.isEligible
                                ? Colors.green.shade700
                                : Colors.orange.shade700,
                          ),
                        ),
                        Text(
                          'Score',
                          style: TextStyle(
                            fontSize: 11,
                            color: Colors.grey.shade600,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 20),

              // Confidence with better styling
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.grey.shade50,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          'Confidence Level',
                          style: TextStyle(
                            fontSize: 13,
                            color: Colors.grey.shade700,
                            fontWeight: FontWeight.w500,
                          ),
                        ),
                        Text(
                          '${(prediction.confidence * 100).toStringAsFixed(1)}%',
                          style: TextStyle(
                            fontSize: 14,
                            fontWeight: FontWeight.bold,
                            color: prediction.isEligible 
                                ? Colors.green.shade700 
                                : Colors.orange.shade700,
                          ),
                        ),
                      ],
                    ),
                    const SizedBox(height: 8),
                    ClipRRect(
                      borderRadius: BorderRadius.circular(8),
                      child: LinearProgressIndicator(
                        value: prediction.confidence,
                        backgroundColor: Colors.grey.shade200,
                        valueColor: AlwaysStoppedAnimation<Color>(
                          prediction.isEligible 
                              ? Colors.green 
                              : Colors.orange,
                        ),
                        minHeight: 10,
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 24),

            // Financial Summary Section
            _buildSectionHeader(
              'Financial Summary',
              Icons.account_balance_wallet,
              Colors.blue,
            ),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.blue.shade50,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.blue.shade200),
              ),
              child: Column(
                children: [
                  _buildEnhancedInfoRow(
                    Icons.trending_up,
                    'Monthly Income',
                    'INR ${prediction.financialSummary.avgMonthlyIncome.abs().toStringAsFixed(2)}',
                    Colors.green,
                  ),
                  const Divider(height: 20),
                  _buildEnhancedInfoRow(
                    Icons.trending_down,
                    'Monthly Expense',
                    'INR ${prediction.financialSummary.avgMonthlyExpense.abs().toStringAsFixed(2)}',
                    Colors.red,
                  ),
                  const Divider(height: 20),
                  _buildEnhancedInfoRow(
                    Icons.savings,
                    'Monthly Savings',
                    'INR ${prediction.financialSummary.avgMonthlySavings.toStringAsFixed(2)}',
                    prediction.financialSummary.avgMonthlySavings >= 0 
                        ? Colors.green 
                        : Colors.red,
                  ),
                  const Divider(height: 20),
                  _buildEnhancedInfoRow(
                    Icons.pie_chart,
                    'Expense Ratio',
                    '${(prediction.financialSummary.expenseRatio * 100).toStringAsFixed(1)}%',
                    prediction.financialSummary.expenseRatio <= 0.65 
                        ? Colors.green 
                        : Colors.orange,
                  ),
                  const Divider(height: 20),
                  _buildEnhancedInfoRow(
                    Icons.account_balance,
                    'Avg Balance',
                    'INR ${prediction.financialSummary.avgBalance.toStringAsFixed(2)}',
                    Colors.blue,
                  ),
                  const Divider(height: 20),
                  _buildEnhancedInfoRow(
                    Icons.show_chart,
                    'Income Stability',
                    prediction.financialSummary.incomeStability.abs() < 0.30
                        ? 'Stable'
                        : 'Variable',
                    prediction.financialSummary.incomeStability.abs() < 0.30
                        ? Colors.green
                        : Colors.orange,
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),

            // Rule Assessment with Points
            _buildSectionHeader(
              'Rule Assessment',
              Icons.rule,
              Colors.purple,
            ),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.purple.shade50,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.purple.shade200),
              ),
              child: Column(
                children: [
                  _buildEnhancedRuleRow('Income Sufficient', prediction.ruleAssessment.incomeSufficient, 2),
                  const SizedBox(height: 12),
                  _buildEnhancedRuleRow('Expense Ratio Acceptable', prediction.ruleAssessment.expenseRatioAcceptable, 3),
                  const SizedBox(height: 12),
                  _buildEnhancedRuleRow('Savings Adequate', prediction.ruleAssessment.savingsAdequate, 2),
                  const SizedBox(height: 12),
                  _buildEnhancedRuleRow('Balance Sufficient', prediction.ruleAssessment.balanceSufficient, 2),
                  const SizedBox(height: 12),
                  _buildEnhancedRuleRow('Income Stable', prediction.ruleAssessment.incomeStable, 1),
                ],
              ),
            ),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: prediction.score >= 7
                      ? [Colors.green.shade400, Colors.green.shade600]
                      : [Colors.orange.shade400, Colors.orange.shade600],
                ),
                borderRadius: BorderRadius.circular(12),
                boxShadow: [
                  BoxShadow(
                    color: (prediction.score >= 7 ? Colors.green : Colors.orange).withOpacity(0.3),
                    blurRadius: 8,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Row(
                    children: [
                      const Icon(Icons.stars, color: Colors.white, size: 28),
                      const SizedBox(width: 12),
                      Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text(
                            'Total Score',
                            style: TextStyle(
                              fontSize: 14,
                              color: Colors.white70,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                          Text(
                            '${prediction.score}/${prediction.maxScore}',
                            style: const TextStyle(
                              fontSize: 24,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                  Container(
                    padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                    decoration: BoxDecoration(
                      color: Colors.white.withOpacity(0.2),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Text(
                      prediction.score >= 7 ? 'ELIGIBLE' : 'NOT ELIGIBLE',
                      style: const TextStyle(
                        fontSize: 12,
                        fontWeight: FontWeight.bold,
                        color: Colors.white,
                        letterSpacing: 1,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),

            // Detailed Explanation
            _buildSectionHeader(
              'Detailed Explanation',
              Icons.info,
              Colors.teal,
            ),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: Colors.blue.shade50,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(color: Colors.blue.shade200),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  _buildExplanationSection(
                    'Decision',
                    prediction.isEligible
                        ? 'The customer has been assessed as ELIGIBLE for a loan based on the financial analysis.'
                        : 'The customer has been assessed as NOT ELIGIBLE for a loan. The score of ${prediction.score}/10 is below the required threshold of 7/10.',
                    prediction.isEligible ? Colors.green : Colors.orange,
                  ),
                  const SizedBox(height: 16),
                  _buildExplanationSection(
                    'Key Findings',
                    _generateKeyFindings(prediction),
                    Colors.blue,
                  ),
                  const SizedBox(height: 16),
                  _buildExplanationSection(
                    'Recommendations',
                    _generateRecommendations(prediction),
                    Colors.purple,
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),
            
            // Risk Assessment Section
            if (prediction.riskAssessment != null) ...[
              const Divider(height: 32),
              _buildRiskAssessmentSection(prediction.riskAssessment!, prediction),
            ],
            ],
          ),
        ),
      ),
    );
  }
  
  Widget _buildRiskAssessmentSection(RiskAssessment risk, LoanPredictionResponse prediction) {
    // Determine color based on risk score
    MaterialColor riskColor;
    if (risk.riskScore <= 20) {
      riskColor = Colors.green;
    } else if (risk.riskScore <= 40) {
      riskColor = Colors.blue;
    } else if (risk.riskScore <= 60) {
      riskColor = Colors.orange;
    } else if (risk.riskScore <= 75) {
      riskColor = Colors.deepOrange;
    } else {
      riskColor = Colors.red;
    }
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        _buildSectionHeader(
          'Risk Assessment (Bank-Style)',
          Icons.assessment,
          Colors.indigo,
        ),
        const SizedBox(height: 16),
        
        // Risk Score Card
        Container(
          padding: const EdgeInsets.all(16),
          decoration: BoxDecoration(
            color: riskColor.shade50,
            borderRadius: BorderRadius.circular(12),
            border: Border.all(color: riskColor.shade200, width: 2),
          ),
          child: Column(
            children: [
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    'Risk Score',
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  Text(
                    '${risk.riskScore.toInt()}/100',
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                      color: riskColor.shade700,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              LinearProgressIndicator(
                value: risk.riskScore / 100,
                backgroundColor: Colors.grey.shade200,
                valueColor: AlwaysStoppedAnimation<Color>(riskColor),
                minHeight: 8,
              ),
              const SizedBox(height: 12),
              Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  _buildRiskInfo('Risk Level', risk.riskLevel, riskColor),
                  _buildRiskInfo('Decision', risk.decision, riskColor),
                ],
              ),
              const SizedBox(height: 8),
              _buildRiskInfo('Interest Range', risk.interestRange, riskColor),
            ],
          ),
        ),
        const SizedBox(height: 16),
        
        // Risk Breakdown with Calculations
        _buildSectionHeader(
          'Risk Breakdown',
          Icons.analytics,
          Colors.deepPurple,
        ),
        const SizedBox(height: 16),
        _buildRiskBreakdownWithCalculation(
          'Surplus Ratio',
          risk.riskBreakdown.surplusRisk,
          30,
          risk.riskBreakdown.surplusRatio,
          prediction.financialSummary.avgMonthlyIncome,
          prediction.financialSummary.avgMonthlySavings,
        ),
        _buildRiskBreakdownWithCalculation(
          'FOIR',
          risk.riskBreakdown.foirRisk,
          25,
          risk.riskBreakdown.foir,
          prediction.financialSummary.avgMonthlyIncome,
          null,
        ),
        _buildRiskBreakdownWithCalculation(
          'Expense Ratio',
          risk.riskBreakdown.expenseRisk,
          20,
          risk.riskBreakdown.expenseRatio,
          prediction.financialSummary.avgMonthlyIncome,
          prediction.financialSummary.avgMonthlyExpense,
        ),
        _buildRiskBreakdownWithCalculation(
          'Salary Stability',
          risk.riskBreakdown.salaryRisk,
          15,
          risk.riskBreakdown.salaryConsistency,
          null, // Will calculate from consistency ratio
          null,
        ),
        _buildDisciplineRiskRow(
          risk.riskBreakdown.disciplineRisk,
          10,
          risk.riskBreakdown.negativeBalanceDays,
          risk.riskBreakdown.emiBounceCount,
        ),
        
        const SizedBox(height: 16),
        
        // Total Risk Score Calculation
        Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            gradient: LinearGradient(
              colors: [Colors.indigo.shade50, Colors.purple.shade50],
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
            ),
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: Colors.indigo.shade200, width: 2),
            boxShadow: [
              BoxShadow(
                color: Colors.indigo.shade100,
                blurRadius: 8,
                offset: const Offset(0, 4),
              ),
            ],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: Colors.indigo.shade100,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    child: const Icon(
                      Icons.calculate,
                      color: Colors.indigo,
                      size: 24,
                    ),
                  ),
                  const SizedBox(width: 12),
                  const Text(
                    'Total Risk Score Calculation',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: Colors.indigo,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 16),
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      '${risk.riskBreakdown.surplusRisk.toInt()} + '
                      '${risk.riskBreakdown.foirRisk.toInt()} + '
                      '${risk.riskBreakdown.expenseRisk.toInt()} + '
                      '${risk.riskBreakdown.salaryRisk.toInt()} + '
                      '${risk.riskBreakdown.disciplineRisk.toInt()}',
                      style: const TextStyle(
                        fontSize: 16,
                        fontFamily: 'monospace',
                        fontWeight: FontWeight.w500,
                        color: Colors.grey,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Row(
                      children: [
                        Container(
                          width: 2,
                          height: 20,
                          color: Colors.indigo,
                        ),
                        const SizedBox(width: 8),
                        Text(
                          '= ${risk.riskScore.toInt()}/100',
                          style: TextStyle(
                            fontSize: 20,
                            fontFamily: 'monospace',
                            fontWeight: FontWeight.bold,
                            color: _getRiskColor(risk.riskScore).shade700,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 12),
              Container(
                padding: const EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.indigo.shade50,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(Icons.info_outline, size: 16, color: Colors.indigo.shade700),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Formula: Surplus Risk (30) + FOIR Risk (25) + Expense Risk (20) + Salary Risk (15) + Discipline Risk (10)',
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.indigo.shade700,
                          fontStyle: FontStyle.italic,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
        
        const SizedBox(height: 16),
        
        // Loan Affordability
        if (risk.maxAffordableEmi > 0) ...[
          _buildSectionHeader(
            'Loan Affordability',
            Icons.monetization_on,
            Colors.teal,
          ),
          const SizedBox(height: 16),
          Container(
            padding: const EdgeInsets.all(20),
            decoration: BoxDecoration(
              gradient: LinearGradient(
                colors: [Colors.teal.shade50, Colors.cyan.shade50],
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
              ),
              borderRadius: BorderRadius.circular(16),
              border: Border.all(color: Colors.teal.shade200, width: 2),
              boxShadow: [
                BoxShadow(
                  color: Colors.teal.shade100,
                  blurRadius: 8,
                  offset: const Offset(0, 4),
                ),
              ],
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                _buildEnhancedInfoRow(
                  Icons.payment,
                  'Max Affordable EMI',
                  'INR ${risk.maxAffordableEmi.toStringAsFixed(2)}',
                  Colors.teal,
                ),
                const SizedBox(height: 20),
                
                // Loan Tenure Selector
                Row(
                  children: [
                    Icon(Icons.calendar_today, color: Colors.teal.shade700, size: 20),
                    const SizedBox(width: 8),
                    const Text(
                      'Loan Tenure:',
                      style: TextStyle(
                        fontSize: 14,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                    const Spacer(),
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      decoration: BoxDecoration(
                        color: Colors.white,
                        borderRadius: BorderRadius.circular(8),
                        border: Border.all(color: Colors.teal.shade300),
                      ),
                      child: DropdownButton<int>(
                        value: _selectedTenureMonths,
                        underline: const SizedBox(),
                        isDense: true,
                        items: [3, 6, 9, 12, 24, 36, 48, 60, 72, 84, 96].map((months) {
                          String displayText;
                          if (months < 12) {
                            displayText = '$months months';
                          } else {
                            displayText = '$months months (${(months / 12).toStringAsFixed(0)} years)';
                          }
                          return DropdownMenuItem<int>(
                            value: months,
                            child: Text(
                              displayText,
                              style: const TextStyle(fontSize: 14),
                            ),
                          );
                        }).toList(),
                        onChanged: (value) {
                          if (value != null) {
                            setState(() {
                              _selectedTenureMonths = value;
                            });
                          }
                        },
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 20),
                Container(
                  height: 1,
                  color: Colors.teal.shade200,
                ),
                const SizedBox(height: 20),
                
                // Calculated Loan Amount
                _buildLoanAmountDisplay(
                  risk.maxAffordableEmi,
                  _selectedTenureMonths,
                  prediction.financialSummary.avgMonthlyIncome,
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }
  
  Widget _buildRiskInfo(String label, String value, MaterialColor color) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          label,
          style: TextStyle(
            fontSize: 12,
            color: Colors.grey.shade600,
          ),
        ),
        const SizedBox(height: 4),
        Text(
          value,
          style: TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.bold,
            color: color.shade700,
          ),
        ),
      ],
    );
  }
  
  Widget _buildRiskBreakdownWithCalculation(
    String label,
    double risk,
    int maxRisk,
    double calculatedValue,
    double? value1,
    double? value2,
  ) {
    final percentage = (risk / maxRisk * 100).clamp(0.0, 100.0);
    MaterialColor riskColor;
    if (percentage < 33) {
      riskColor = Colors.green;
    } else if (percentage < 66) {
      riskColor = Colors.orange;
    } else {
      riskColor = Colors.red;
    }
    
    IconData icon;
    if (label == 'Surplus Ratio') {
      icon = Icons.trending_up;
    } else if (label == 'FOIR') {
      icon = Icons.account_balance;
    } else if (label == 'Expense Ratio') {
      icon = Icons.shopping_cart;
    } else {
      icon = Icons.calendar_today;
    }
    
    String calculationText = '';
    
    if (label == 'Surplus Ratio' && value1 != null && value2 != null) {
      // For surplus ratio: savings / income
      double actualRatio = value1 > 0 ? (value2 / value1) : 0;
      calculationText = 'Surplus (${value2.toStringAsFixed(2)}) / Income (${value1.toStringAsFixed(2)}) = ${(actualRatio * 100).toStringAsFixed(2)}%';
    } else if (label == 'FOIR' && value1 != null) {
      // FOIR is already a ratio (0-1), convert to percentage
      double percentageValue = (calculatedValue.abs() * 100);
      calculationText = 'Existing EMI / Income (${value1.toStringAsFixed(2)}) = ${percentageValue.toStringAsFixed(2)}%';
    } else if (label == 'Expense Ratio' && value1 != null && value2 != null) {
      // For expense ratio: expense / income
      double actualRatio = value1 > 0 ? (value2 / value1) : 0;
      calculationText = 'Expense (${value2.toStringAsFixed(2)}) / Income (${value1.toStringAsFixed(2)}) = ${(actualRatio * 100).toStringAsFixed(2)}%';
    } else if (label == 'Salary Stability') {
      // Salary consistency is already a ratio (0-1), convert to percentage
      double percentageValue = (calculatedValue.abs() * 100);
      calculationText = 'Months with Salary / Total Months = ${percentageValue.toStringAsFixed(1)}%';
    }
    
    return Padding(
      padding: const EdgeInsets.only(bottom: 12.0),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: riskColor.shade200, width: 1.5),
          boxShadow: [
            BoxShadow(
              color: Colors.grey.shade200,
              blurRadius: 4,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: riskColor.shade50,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(icon, color: riskColor.shade700, size: 20),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: Text(
                    label,
                    style: const TextStyle(
                      fontSize: 15,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: riskColor.shade100,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    '${risk.toInt()}/$maxRisk',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      color: riskColor.shade700,
                    ),
                  ),
                ),
              ],
            ),
            if (calculationText.isNotEmpty) ...[
              const SizedBox(height: 10),
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: Colors.grey.shade50,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Row(
                  children: [
                    Icon(Icons.calculate, size: 16, color: Colors.grey.shade600),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        calculationText,
                        style: TextStyle(
                          fontSize: 12,
                          color: Colors.grey.shade700,
                          fontFamily: 'monospace',
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ],
            const SizedBox(height: 10),
            ClipRRect(
              borderRadius: BorderRadius.circular(6),
              child: LinearProgressIndicator(
                value: risk / maxRisk,
                backgroundColor: Colors.grey.shade200,
                valueColor: AlwaysStoppedAnimation<Color>(riskColor),
                minHeight: 8,
              ),
            ),
          ],
        ),
      ),
    );
  }
  
  Widget _buildDisciplineRiskRow(
    double risk,
    int maxRisk,
    int negativeBalanceDays,
    int emiBounceCount,
  ) {
    final percentage = (risk / maxRisk * 100).clamp(0.0, 100.0);
    MaterialColor riskColor;
    if (percentage < 33) {
      riskColor = Colors.green;
    } else if (percentage < 66) {
      riskColor = Colors.orange;
    } else {
      riskColor = Colors.red;
    }
    
    String calculationText = '';
    if (negativeBalanceDays > 0) {
      calculationText = 'Negative Balance Days: $negativeBalanceDays';
    } else {
      calculationText = 'Negative Balance Days: 0 (Good)';
    }
    
    if (emiBounceCount > 0) {
      calculationText += '\nEMI Bounces: $emiBounceCount (+10 penalty)';
    } else {
      calculationText += '\nEMI Bounces: 0 (Good)';
    }
    
    return Padding(
      padding: const EdgeInsets.only(bottom: 12.0),
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(12),
          border: Border.all(color: riskColor.shade200, width: 1.5),
          boxShadow: [
            BoxShadow(
              color: Colors.grey.shade200,
              blurRadius: 4,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(8),
                  decoration: BoxDecoration(
                    color: riskColor.shade50,
                    borderRadius: BorderRadius.circular(8),
                  ),
                  child: Icon(Icons.security, color: riskColor.shade700, size: 20),
                ),
                const SizedBox(width: 12),
                const Expanded(
                  child: Text(
                    'Banking Discipline',
                    style: TextStyle(
                      fontSize: 15,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  decoration: BoxDecoration(
                    color: riskColor.shade100,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    '${risk.toInt()}/$maxRisk${emiBounceCount > 0 ? ' (+10)' : ''}',
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      color: riskColor.shade700,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 10),
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: Colors.grey.shade50,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(Icons.info_outline, size: 16, color: Colors.grey.shade600),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      calculationText,
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.grey.shade700,
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 10),
            ClipRRect(
              borderRadius: BorderRadius.circular(6),
              child: LinearProgressIndicator(
                value: risk / maxRisk,
                backgroundColor: Colors.grey.shade200,
                valueColor: AlwaysStoppedAnimation<Color>(riskColor),
                minHeight: 8,
              ),
            ),
          ],
        ),
      ),
    );
  }

  MaterialColor _getRiskColor(double riskScore) {
    if (riskScore <= 20) {
      return Colors.green;
    } else if (riskScore <= 40) {
      return Colors.blue;
    } else if (riskScore <= 60) {
      return Colors.orange;
    } else if (riskScore <= 75) {
      return Colors.deepOrange;
    } else {
      return Colors.red;
    }
  }
  
  double _calculateLoanAmount(double maxAffordableEmi, int tenureMonths, double monthlyIncome) {
    // Formula: min(EMI × tenure, income × 15)
    double emiBasedAmount = maxAffordableEmi * tenureMonths;
    double incomeBasedCap = monthlyIncome * 15;
    return emiBasedAmount < incomeBasedCap ? emiBasedAmount : incomeBasedCap;
  }
  
  Widget _buildLoanAmountDisplay(double maxAffordableEmi, int tenureMonths, double monthlyIncome) {
    double calculatedLoanAmount = _calculateLoanAmount(maxAffordableEmi, tenureMonths, monthlyIncome);
    double emiBasedAmount = maxAffordableEmi * tenureMonths;
    double incomeBasedCap = monthlyIncome * 15;
    bool isEmiLimited = emiBasedAmount < incomeBasedCap;
    
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Container(
              padding: const EdgeInsets.all(10),
              decoration: BoxDecoration(
                color: Colors.teal.shade100,
                borderRadius: BorderRadius.circular(10),
              ),
              child: const Icon(
                Icons.account_balance_wallet,
                color: Colors.teal,
                size: 24,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Max Loan Amount',
                    style: TextStyle(
                      fontSize: 14,
                      color: Colors.grey,
                      fontWeight: FontWeight.w500,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'INR ${calculatedLoanAmount.toStringAsFixed(2)}',
                    style: TextStyle(
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                      color: Colors.teal.shade700,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 16),
        Container(
          padding: const EdgeInsets.all(12),
          decoration: BoxDecoration(
            color: Colors.white.withOpacity(0.7),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Row(
                children: [
                  Icon(Icons.info_outline, size: 16, color: Colors.teal.shade700),
                  const SizedBox(width: 8),
                  Text(
                    'Calculation Details',
                    style: TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                      color: Colors.teal.shade700,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                'EMI-based: ${maxAffordableEmi.toStringAsFixed(2)} × $tenureMonths = ${emiBasedAmount.toStringAsFixed(2)}',
                style: TextStyle(
                  fontSize: 11,
                  color: Colors.grey.shade700,
                  fontFamily: 'monospace',
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Income-based cap: ${monthlyIncome.toStringAsFixed(2)} × 15 = ${incomeBasedCap.toStringAsFixed(2)}',
                style: TextStyle(
                  fontSize: 11,
                  color: Colors.grey.shade700,
                  fontFamily: 'monospace',
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Result: ${isEmiLimited ? "EMI-based" : "Income-based"} (minimum value)',
                style: TextStyle(
                  fontSize: 11,
                  color: Colors.teal.shade700,
                  fontWeight: FontWeight.w500,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
  
  Widget _buildEnhancedInfoRow(IconData icon, String label, String value, Color color) {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: color.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Icon(icon, color: color, size: 20),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Text(
            label,
            style: TextStyle(
              fontSize: 14,
              color: Colors.grey.shade700,
              fontWeight: FontWeight.w500,
            ),
          ),
        ),
        Text(
          value,
          style: TextStyle(
            fontSize: 14,
            fontWeight: FontWeight.bold,
            color: color,
          ),
        ),
      ],
    );
  }
  
  Widget _buildSectionHeader(String title, IconData icon, MaterialColor color) {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(10),
          decoration: BoxDecoration(
            color: color.shade100,
            borderRadius: BorderRadius.circular(10),
          ),
          child: Icon(icon, color: color.shade700, size: 24),
        ),
        const SizedBox(width: 12),
        Text(
          title,
          style: TextStyle(
            fontSize: 20,
            fontWeight: FontWeight.bold,
            color: color.shade700,
          ),
        ),
      ],
    );
  }
  
  Widget _buildEnhancedRuleRow(String label, bool passed, int points) {
    return Row(
      children: [
        Container(
          padding: const EdgeInsets.all(6),
          decoration: BoxDecoration(
            color: passed ? Colors.green.shade100 : Colors.red.shade100,
            borderRadius: BorderRadius.circular(8),
          ),
          child: Icon(
            passed ? Icons.check_circle : Icons.cancel,
            color: passed ? Colors.green.shade700 : Colors.red.shade700,
            size: 20,
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Text(
            label,
            style: const TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.w500,
            ),
          ),
        ),
        Container(
          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
          decoration: BoxDecoration(
            color: passed ? Colors.green.shade100 : Colors.grey.shade200,
            borderRadius: BorderRadius.circular(12),
          ),
          child: Text(
            passed ? '+$points' : '0',
            style: TextStyle(
              fontSize: 13,
              fontWeight: FontWeight.bold,
              color: passed ? Colors.green.shade700 : Colors.grey.shade600,
            ),
          ),
        ),
      ],
    );
  }


  Widget _buildExplanationSection(String title, String content, Color color) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Container(
              width: 4,
              height: 20,
              decoration: BoxDecoration(
                color: color,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
            const SizedBox(width: 8),
            Text(
              title,
              style: TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
                color: color,
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        Padding(
          padding: const EdgeInsets.only(left: 12),
          child: Text(
            content,
            style: const TextStyle(
              fontSize: 13,
              height: 1.5,
            ),
          ),
        ),
      ],
    );
  }

  String _generateKeyFindings(LoanPredictionResponse prediction) {
    final findings = <String>[];
    
    if (prediction.ruleAssessment.incomeSufficient) {
      findings.add('Income is sufficient (above INR 20,000/month)');
    } else {
      findings.add('Income may be below the minimum threshold');
    }
    
    if (prediction.ruleAssessment.expenseRatioAcceptable) {
      findings.add('Expense ratio is within acceptable limits (good financial discipline)');
    } else {
      findings.add('Expense ratio is too high (needs improvement)');
    }
    
    if (prediction.ruleAssessment.savingsAdequate) {
      findings.add('Savings rate is adequate (good for emergencies)');
    } else {
      findings.add('Savings rate needs improvement');
    }
    
    if (prediction.ruleAssessment.balanceSufficient) {
      findings.add('Account balance is sufficient (provides safety buffer)');
    } else {
      findings.add('Account balance may be insufficient');
    }
    
    if (prediction.ruleAssessment.incomeStable) {
      findings.add('Income shows stability (consistent flow)');
    } else {
      findings.add('Income shows high variation (irregular pattern)');
    }
    
    return findings.map((f) => '• $f').join('\n');
  }

  String _generateRecommendations(LoanPredictionResponse prediction) {
    final recommendations = <String>[];
    
    if (!prediction.ruleAssessment.incomeSufficient) {
      recommendations.add('Increase monthly income to at least INR 20,000');
    }
    
    if (!prediction.ruleAssessment.expenseRatioAcceptable) {
      recommendations.add('Reduce monthly expenses to bring expense ratio below 65%');
    }
    
    if (!prediction.ruleAssessment.savingsAdequate) {
      recommendations.add('Increase savings rate to at least 20% of monthly income');
    }
    
    if (!prediction.ruleAssessment.balanceSufficient) {
      recommendations.add('Maintain account balance at least 2x monthly expenses');
    }
    
    if (!prediction.ruleAssessment.incomeStable) {
      recommendations.add('Work towards more stable and consistent income');
    }
    
    if (recommendations.isEmpty) {
      return 'All criteria are met! Customer is eligible for loan.';
    }
    
    return recommendations.map((r) => '• $r').join('\n');
  }

  @override
  void dispose() {
    _customerIdController.dispose();
    _dobController.dispose();
    _genderController.dispose();
    _locationController.dispose();
    super.dispose();
  }
}
