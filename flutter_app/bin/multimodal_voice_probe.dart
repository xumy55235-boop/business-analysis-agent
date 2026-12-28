import 'dart:io';

import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/services/api_stream_client.dart';

/// Cross-runtime E2E probe for v3.2.0 (Multimodal Vision OCR & Voice BI Briefing):
/// Uploads a financial chart PNG (or triggers demo screenshot), verifies sandboxed
/// numeric extraction, synthesizes an executive WAV briefing, downloads the WAV file,
/// and verifies RIFF/WAVE header + pure-Dart SHA-256 parity.
///
/// Usage:
///   `dart run bin/multimodal_voice_probe.dart <base_url> <png_path> <download_dir>`
Future<void> main(List<String> args) async {
  if (args.length < 3) {
    stderr.writeln(
      'Usage: dart run bin/multimodal_voice_probe.dart <base_url> <png_path> <download_dir>',
    );
    exit(2);
  }
  final baseUrl = args[0];
  final pngFile = File(args[1]);
  final downloadDir = Directory(args[2]);
  final client = BaAgentApiClient(
    baseUrl: baseUrl,
    timeout: const Duration(seconds: 60),
  );

  final session = await client.createSession(title: 'Dart 多模态与语音简报会话');

  // 1. Upload financial filing PNG screenshot -> Gemini 4 Vision / offline OCR + sandbox verification
  final imgBytes = await pngFile.readAsBytes();
  final vision = await client.extractFilingScreenshot(
    sessionId: session.sessionId,
    imageBytes: imgBytes,
    filename: 'quarterly_filing.png',
    useDemoScreenshot: false,
    saveToSession: true,
  );
  if (!vision.zeroPiiPassed || vision.rowCount < 5) {
    stderr.writeln('Vision OCR extraction invalid: rows=${vision.rowCount}');
    exit(3);
  }

  // 2. Synthesize executive WAV audio briefing
  final briefing = await client.generateVoiceBriefing(
    sessionId: session.sessionId,
    title: '季度财报识图高管语音简报',
  );
  if (!briefing.zeroPiiPassed || briefing.sizeBytes < 1000) {
    stderr.writeln('Voice briefing synthesis invalid: size=${briefing.sizeBytes}');
    exit(4);
  }

  // 3. Download the WAV artifact and verify pure-Dart SHA-256 + RIFF/WAVE magic bytes
  final dl = await client.downloadExportToFile(
    artifact: ExportArtifactRecord(
      exportId: briefing.exportId,
      formatName: 'wav',
      filename: briefing.filename,
      sizeBytes: briefing.sizeBytes,
      sha256: briefing.sha256,
      downloadUrl: briefing.downloadUrl,
      createdAt: 'now',
    ),
    outputDir: downloadDir,
  );
  final savedBytes = await File(dl.savedPath).readAsBytes();
  final isRiffWave = savedBytes.length >= 12 &&
      String.fromCharCodes(savedBytes.sublist(0, 4)) == 'RIFF' &&
      String.fromCharCodes(savedBytes.sublist(8, 12)) == 'WAVE';
  if (!dl.checksumVerified || !isRiffWave) {
    stderr.writeln('WAV download verification failed: verified=${dl.checksumVerified}, riff=$isRiffWave');
    exit(5);
  }

  stdout.writeln(
    '[DART_MULTIMODAL_OK] vision_rows=${vision.rowCount} '
    'yoy_growth=${vision.verifiedMetrics['yoy_revenue_growth_pct']} '
    'wav_bytes=${dl.byteLength} '
    'riff_wave=true sha256_ok=true',
  );
}
