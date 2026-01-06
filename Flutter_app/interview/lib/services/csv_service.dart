import 'dart:io';
import 'dart:convert';
import 'package:csv/csv.dart';
import 'package:path_provider/path_provider.dart';
import 'package:path/path.dart' as path;

/// CSV Service for extracting customer IDs and splitting CSV files
class CsvService {
  /// Extract unique customer IDs from CSV file
  static Future<List<String>> extractCustomerIds(String csvFilePath) async {
    try {
      final file = File(csvFilePath);
      if (!await file.exists()) {
        throw Exception('CSV file not found: $csvFilePath');
      }

      final input = file.openRead();
      final fields = await input
          .transform(const Utf8Decoder())
          .transform(const CsvToListConverter())
          .toList();

      if (fields.isEmpty) {
        throw Exception('CSV file is empty');
      }

      // Find CustomerID column index (assuming header row)
      final headerRow = fields[0];
      int customerIdIndex = -1;
      
      for (int i = 0; i < headerRow.length; i++) {
        final header = headerRow[i].toString().toUpperCase();
        if (header.contains('CUSTOMERID') || header.contains('CUSTOMER_ID')) {
          customerIdIndex = i;
          break;
        }
      }

      if (customerIdIndex == -1) {
        throw Exception('CustomerID column not found in CSV');
      }

      // Extract unique customer IDs (skip header row)
      final Set<String> customerIds = {};
      for (int i = 1; i < fields.length; i++) {
        if (i < fields[i].length && fields[i][customerIdIndex] != null) {
          customerIds.add(fields[i][customerIdIndex].toString().trim());
        }
      }

      return customerIds.toList()..sort();
    } catch (e) {
      throw Exception('Error extracting customer IDs: $e');
    }
  }

  /// Split CSV file by customer IDs and create separate CSV files
  static Future<List<String>> splitCsvByCustomers({
    required String csvFilePath,
    required List<String> customerIds,
  }) async {
    try {
      final file = File(csvFilePath);
      if (!await file.exists()) {
        throw Exception('CSV file not found: $csvFilePath');
      }

      // Read CSV file
      final input = file.openRead();
      final fields = await input
          .transform(const Utf8Decoder())
          .transform(const CsvToListConverter())
          .toList();

      if (fields.isEmpty) {
        throw Exception('CSV file is empty');
      }

      // Find CustomerID column index
      final headerRow = fields[0];
      int customerIdIndex = -1;
      
      for (int i = 0; i < headerRow.length; i++) {
        final header = headerRow[i].toString().toUpperCase();
        if (header.contains('CUSTOMERID') || header.contains('CUSTOMER_ID')) {
          customerIdIndex = i;
          break;
        }
      }

      if (customerIdIndex == -1) {
        throw Exception('CustomerID column not found in CSV');
      }

      // Get directory for output files
      final directory = await getApplicationDocumentsDirectory();
      final outputDir = Directory(path.join(directory.path, 'split_csvs'));
      if (!await outputDir.exists()) {
        await outputDir.create(recursive: true);
      }

      final List<String> createdFiles = [];

      // Create separate CSV file for each customer
      for (final customerId in customerIds) {
        // Filter rows for this customer
        final customerRows = [headerRow]; // Include header
        
        for (int i = 1; i < fields.length; i++) {
          if (i < fields[i].length && 
              fields[i][customerIdIndex] != null &&
              fields[i][customerIdIndex].toString().trim() == customerId) {
            customerRows.add(fields[i]);
          }
        }

        // Only create file if customer has transactions
        if (customerRows.length > 1) {
          // Create CSV content
          final csvContent = const ListToCsvConverter().convert(customerRows);
          
          // Generate output filename
          final originalFileName = path.basenameWithoutExtension(csvFilePath);
          final outputFileName = '${originalFileName}_${customerId}.csv';
          final outputPath = path.join(outputDir.path, outputFileName);
          
          // Write to file
          final outputFile = File(outputPath);
          await outputFile.writeAsString(csvContent);
          
          createdFiles.add(outputPath);
        }
      }

      return createdFiles;
    } catch (e) {
      throw Exception('Error splitting CSV: $e');
    }
  }

  /// Get file info (row count, customer count, etc.)
  static Future<Map<String, dynamic>> getCsvInfo(String csvFilePath) async {
    try {
      final file = File(csvFilePath);
      if (!await file.exists()) {
        throw Exception('CSV file not found: $csvFilePath');
      }

      final input = file.openRead();
      final fields = await input
          .transform(const Utf8Decoder())
          .transform(const CsvToListConverter())
          .toList();

      if (fields.isEmpty) {
        throw Exception('CSV file is empty');
      }

      // Find CustomerID column index
      final headerRow = fields[0];
      int customerIdIndex = -1;
      
      for (int i = 0; i < headerRow.length; i++) {
        final header = headerRow[i].toString().toUpperCase();
        if (header.contains('CUSTOMERID') || header.contains('CUSTOMER_ID')) {
          customerIdIndex = i;
          break;
        }
      }

      // Count unique customers
      final Set<String> customerIds = {};
      for (int i = 1; i < fields.length; i++) {
        if (customerIdIndex != -1 && 
            i < fields[i].length && 
            fields[i][customerIdIndex] != null) {
          customerIds.add(fields[i][customerIdIndex].toString().trim());
        }
      }

      return {
        'totalRows': fields.length - 1, // Exclude header
        'totalCustomers': customerIds.length,
        'customerIds': customerIds.toList()..sort(),
        'columns': headerRow.map((e) => e.toString()).toList(),
      };
    } catch (e) {
      throw Exception('Error getting CSV info: $e');
    }
  }
}

