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
      elevation: 4,
      margin: const EdgeInsets.only(top: 16),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Prediction Header
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 16,
                    vertical: 8,
                  ),
                  decoration: BoxDecoration(
                    color: prediction.isEligible
                        ? Colors.green.shade100
                        : Colors.red.shade100,
                    borderRadius: BorderRadius.circular(20),
                  ),
                  child: Text(
                    prediction.prediction,
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: prediction.isEligible ? Colors.green : Colors.red,
                    ),
                  ),
                ),
                const Spacer(),
                Text(
                  'Score: ${prediction.score}/${prediction.maxScore}',
                  style: const TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),

            // Confidence
            LinearProgressIndicator(
              value: prediction.confidence,
              backgroundColor: Colors.grey.shade200,
              valueColor: AlwaysStoppedAnimation<Color>(
                prediction.isEligible ? Colors.green : Colors.red,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Confidence: ${(prediction.confidence * 100).toStringAsFixed(1)}%',
              style: const TextStyle(fontSize: 14),
            ),
            const Divider(height: 32),

            // Financial Summary
            const Text(
              'Financial Summary',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 12),
            _buildInfoRow(
              'Monthly Income',
              'INR ${prediction.financialSummary.avgMonthlyIncome.abs().toStringAsFixed(2)}',
            ),
            _buildInfoRow(
              'Monthly Expense',
              'INR ${prediction.financialSummary.avgMonthlyExpense.abs().toStringAsFixed(2)}',
            ),
            _buildInfoRow(
              'Monthly Savings',
              'INR ${prediction.financialSummary.avgMonthlySavings.toStringAsFixed(2)}',
            ),
            _buildInfoRow(
              'Expense Ratio',
              '${(prediction.financialSummary.expenseRatio * 100).toStringAsFixed(1)}%',
            ),
            _buildInfoRow(
              'Avg Balance',
              'INR ${prediction.financialSummary.avgBalance.toStringAsFixed(2)}',
            ),
            _buildInfoRow(
              'Income Stability',
              prediction.financialSummary.incomeStability.abs() < 0.30
                  ? 'Stable'
                  : 'Variable',
            ),
            const Divider(height: 32),

            // Rule Assessment with Points
            const Text(
              'Rule Assessment (Score Breakdown)',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 12),
            _buildRuleRowWithPoints('Income Sufficient', prediction.ruleAssessment.incomeSufficient, 2),
            _buildRuleRowWithPoints('Expense Ratio Acceptable', prediction.ruleAssessment.expenseRatioAcceptable, 3),
            _buildRuleRowWithPoints('Savings Adequate', prediction.ruleAssessment.savingsAdequate, 2),
            _buildRuleRowWithPoints('Balance Sufficient', prediction.ruleAssessment.balanceSufficient, 2),
            _buildRuleRowWithPoints('Income Stable', prediction.ruleAssessment.incomeStable, 1),
            const SizedBox(height: 16),
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: prediction.score >= 7 ? Colors.green.shade50 : Colors.orange.shade50,
                borderRadius: BorderRadius.circular(8),
                border: Border.all(
                  color: prediction.score >= 7 ? Colors.green.shade200 : Colors.orange.shade200,
                ),
              ),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  const Text(
                    'Total Score',
                    style: TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  Text(
                    '${prediction.score}/${prediction.maxScore}',
                    style: TextStyle(
                      fontSize: 18,
                      fontWeight: FontWeight.bold,
                      color: prediction.score >= 7 ? Colors.green.shade700 : Colors.orange.shade700,
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 8),
            Text(
              prediction.score >= 7
                  ? 'Status: ELIGIBLE (Score meets requirement)'
                  : 'Status: NOT ELIGIBLE (Score below ${prediction.maxScore - prediction.score} points)',
              style: TextStyle(
                fontSize: 14,
                fontWeight: FontWeight.w500,
                color: prediction.score >= 7 ? Colors.green.shade700 : Colors.orange.shade700,
              ),
            ),
            const Divider(height: 32),

            // Detailed Explanation
            const Text(
              'Detailed Explanation',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 12),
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
            const SizedBox(height: 12),
            // Full Explanation Text
            Container(
              padding: const EdgeInsets.all(12),
              decoration: BoxDecoration(
                color: Colors.grey.shade100,
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                prediction.explanation,
                style: const TextStyle(fontSize: 13),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4.0),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: const TextStyle(fontSize: 14)),
          Text(
            value,
            style: const TextStyle(
              fontSize: 14,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRuleRowWithPoints(String label, bool passed, int points) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6.0),
      child: Row(
        children: [
          Icon(
            passed ? Icons.check_circle : Icons.cancel,
            color: passed ? Colors.green : Colors.red,
            size: 22,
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
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
            decoration: BoxDecoration(
              color: passed ? Colors.green.shade100 : Colors.grey.shade200,
              borderRadius: BorderRadius.circular(12),
            ),
            child: Text(
              passed ? '+$points' : '0',
              style: TextStyle(
                fontSize: 12,
                fontWeight: FontWeight.bold,
                color: passed ? Colors.green.shade700 : Colors.grey.shade600,
              ),
            ),
          ),
        ],
      ),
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
