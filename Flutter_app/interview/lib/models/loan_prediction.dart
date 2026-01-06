/// Loan Eligibility Prediction Models
class LoanPredictionRequest {
  final String? csvFilePath;
  final String? customerId;
  final List<Transaction>? transactions;
  final CustomerInfo? customerInfo;

  LoanPredictionRequest({
    this.csvFilePath,
    this.customerId,
    this.transactions,
    this.customerInfo,
  });

  Map<String, dynamic> toJson() {
    final Map<String, dynamic> json = {};
    
    if (csvFilePath != null) {
      json['csv_file_path'] = csvFilePath;
    }
    if (customerId != null) {
      json['customer_id'] = customerId;
    }
    if (transactions != null) {
      json['transactions'] = transactions!.map((t) => t.toJson()).toList();
    }
    if (customerInfo != null) {
      json['customer_info'] = customerInfo!.toJson();
    }
    
    return json;
  }
}

class Transaction {
  final String transactionId;
  final String date;
  final double amount;
  final double balance;
  final String type; // 'credit' or 'debit'

  Transaction({
    required this.transactionId,
    required this.date,
    required this.amount,
    required this.balance,
    required this.type,
  });

  Map<String, dynamic> toJson() => {
        'transaction_id': transactionId,
        'date': date,
        'amount': amount,
        'balance': balance,
        'type': type,
      };
}

class CustomerInfo {
  final String gender;
  final String location;
  final String dob;

  CustomerInfo({
    required this.gender,
    required this.location,
    required this.dob,
  });

  Map<String, dynamic> toJson() => {
        'gender': gender,
        'location': location,
        'dob': dob,
      };
}

class LoanPredictionResponse {
  final String customerId;
  final String prediction; // 'YES' or 'NO'
  final double confidence;
  final int score;
  final int maxScore;
  final String explanation;
  final FinancialSummary financialSummary;
  final RuleAssessment ruleAssessment;
  final RiskAssessment? riskAssessment; // Optional risk assessment

  LoanPredictionResponse({
    required this.customerId,
    required this.prediction,
    required this.confidence,
    required this.score,
    required this.maxScore,
    required this.explanation,
    required this.financialSummary,
    required this.ruleAssessment,
    this.riskAssessment,
  });

  factory LoanPredictionResponse.fromJson(Map<String, dynamic> json) {
    return LoanPredictionResponse(
      customerId: json['customer_id'] ?? '',
      prediction: json['prediction'] ?? 'NO',
      confidence: (json['confidence'] ?? 0.0).toDouble(),
      score: json['score'] ?? 0,
      maxScore: json['max_score'] ?? 10,
      explanation: json['explanation'] ?? '',
      financialSummary: FinancialSummary.fromJson(
        json['financial_summary'] ?? {},
      ),
      ruleAssessment: RuleAssessment.fromJson(
        json['rule_assessment'] ?? {},
      ),
      riskAssessment: json['risk_assessment'] != null
          ? RiskAssessment.fromJson(json['risk_assessment'])
          : null,
    );
  }

  bool get isEligible => prediction == 'YES';
}

class FinancialSummary {
  final double avgMonthlyIncome;
  final double avgMonthlyExpense;
  final double avgMonthlySavings;
  final double expenseRatio;
  final double avgBalance;
  final double incomeStability;

  FinancialSummary({
    required this.avgMonthlyIncome,
    required this.avgMonthlyExpense,
    required this.avgMonthlySavings,
    required this.expenseRatio,
    required this.avgBalance,
    required this.incomeStability,
  });

  factory FinancialSummary.fromJson(Map<String, dynamic> json) {
    return FinancialSummary(
      avgMonthlyIncome: (json['avg_monthly_income'] ?? 0.0).toDouble(),
      avgMonthlyExpense: (json['avg_monthly_expense'] ?? 0.0).toDouble(),
      avgMonthlySavings: (json['avg_monthly_savings'] ?? 0.0).toDouble(),
      expenseRatio: (json['expense_ratio'] ?? 0.0).toDouble(),
      avgBalance: (json['avg_balance'] ?? 0.0).toDouble(),
      incomeStability: (json['income_stability'] ?? 0.0).toDouble(),
    );
  }
}

class RuleAssessment {
  final bool incomeSufficient;
  final bool expenseRatioAcceptable;
  final bool savingsAdequate;
  final bool balanceSufficient;
  final bool incomeStable;

  RuleAssessment({
    required this.incomeSufficient,
    required this.expenseRatioAcceptable,
    required this.savingsAdequate,
    required this.balanceSufficient,
    required this.incomeStable,
  });

  factory RuleAssessment.fromJson(Map<String, dynamic> json) {
    return RuleAssessment(
      incomeSufficient: json['income_sufficient'] ?? false,
      expenseRatioAcceptable: json['expense_ratio_acceptable'] ?? false,
      savingsAdequate: json['savings_adequate'] ?? false,
      balanceSufficient: json['balance_sufficient'] ?? false,
      incomeStable: json['income_stable'] ?? false,
    );
  }
}

class RiskAssessment {
  final double riskScore;
  final String riskLevel;
  final String decision;
  final String interestRange;
  final double maxAffordableEmi;
  final double maxLoanAmount;
  final RiskBreakdown riskBreakdown;

  RiskAssessment({
    required this.riskScore,
    required this.riskLevel,
    required this.decision,
    required this.interestRange,
    required this.maxAffordableEmi,
    required this.maxLoanAmount,
    required this.riskBreakdown,
  });

  factory RiskAssessment.fromJson(Map<String, dynamic> json) {
    return RiskAssessment(
      riskScore: (json['risk_score'] ?? 0.0).toDouble(),
      riskLevel: json['risk_level'] ?? 'Unknown',
      decision: json['decision'] ?? 'Unknown',
      interestRange: json['interest_range'] ?? 'N/A',
      maxAffordableEmi: (json['max_affordable_emi'] ?? 0.0).toDouble(),
      maxLoanAmount: (json['max_loan_amount'] ?? 0.0).toDouble(),
      riskBreakdown: RiskBreakdown.fromJson(
        json['risk_breakdown'] ?? {},
      ),
    );
  }
}

class RiskBreakdown {
  final double surplusRisk;
  final double foirRisk;
  final double expenseRisk;
  final double salaryRisk;
  final double disciplineRisk;
  // Calculation values
  final double surplusRatio;
  final double foir;
  final double expenseRatio;
  final double salaryConsistency;
  final int negativeBalanceDays;
  final int emiBounceCount;

  RiskBreakdown({
    required this.surplusRisk,
    required this.foirRisk,
    required this.expenseRisk,
    required this.salaryRisk,
    required this.disciplineRisk,
    required this.surplusRatio,
    required this.foir,
    required this.expenseRatio,
    required this.salaryConsistency,
    required this.negativeBalanceDays,
    required this.emiBounceCount,
  });

  factory RiskBreakdown.fromJson(Map<String, dynamic> json) {
    return RiskBreakdown(
      surplusRisk: (json['surplus_risk'] ?? 0.0).toDouble(),
      foirRisk: (json['foir_risk'] ?? 0.0).toDouble(),
      expenseRisk: (json['expense_risk'] ?? 0.0).toDouble(),
      salaryRisk: (json['salary_risk'] ?? 0.0).toDouble(),
      disciplineRisk: (json['discipline_risk'] ?? 0.0).toDouble(),
      surplusRatio: (json['surplus_ratio'] ?? 0.0).toDouble(),
      foir: (json['foir'] ?? 0.0).toDouble(),
      expenseRatio: (json['expense_ratio'] ?? 0.0).toDouble(),
      salaryConsistency: (json['salary_consistency'] ?? 0.0).toDouble(),
      negativeBalanceDays: json['negative_balance_days'] ?? 0,
      emiBounceCount: json['emi_bounce_count'] ?? 0,
    );
  }
}

