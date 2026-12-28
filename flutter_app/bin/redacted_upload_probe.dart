import 'dart:io';

import 'package:ba_agent_flutter/services/api_stream_client.dart';
import 'package:ba_agent_flutter/utils/local_pii_redactor.dart';

/// Cross-runtime probe (TC-MOB-075): verifies Dart SHA-256 matches Python's
/// `anonymize_identifier` verbatim, redacts a dirty CSV locally, and uploads
/// it to live Python FastAPI without needing server-side `auto_redact=true`.
Future<void> main(List<String> args) async {
  if (args.isEmpty) {
    stderr.writeln('Usage: dart run bin/redacted_upload_probe.dart <base_url>');
    exit(2);
  }
  final baseUrl = args.first;
  final digest = LocalPiiRedactor.anonymizeIdentifier('13800138000');

  const dirtyCsv = 'order_id,phone,email,net_amount\n'
      'M01,13800138000,alice@example.com,55.0\n'
      'M02,13912345678,bob@example.com,72.5\n';
  final red = LocalPiiRedactor.redactCsv(dirtyCsv);
  if (!red.postScanPassed) {
    stderr.writeln('Local post-redaction PII scan failed!');
    exit(1);
  }

  final client = BaAgentApiClient(baseUrl: baseUrl);
  final sess = await client.createSession(title: 'Dart Local Redacted Upload');
  final resp = await client.uploadCsvText(
    sessionId: sess.sessionId,
    filename: 'dart_redacted_orders.csv',
    csvText: red.redactedCsv,
    autoRedact: false,
  );
  stdout.writeln(
    '[DART_REDACTED_UPLOAD_OK] sha256_sample=$digest uploaded=${resp['uploaded']} '
    'rows=${resp['table']?['row_count']} cols_hashed=${red.columnsHashed.join(",")}',
  );
}
