import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/utils/local_pii_redactor.dart';

/// Pure-Dart REST + SSE streaming client for the shared FastAPI backend.
///
/// Uses `dart:io` `HttpClient` directly so both Windows Desktop and Android
/// builds have zero fragile native HTTP plugin overhead and support true
/// incremental Server-Sent Events (SSE) frame streaming.
class BaAgentApiClient {
  BaAgentApiClient({
    required String baseUrl,
    this.timeout = const Duration(seconds: 15),
  }) : baseUrl = baseUrl.endsWith('/')
            ? baseUrl.substring(0, baseUrl.length - 1)
            : baseUrl;

  final String baseUrl;
  final Duration timeout;

  /// Default candidate URLs probed during local / LAN auto-discovery:
  /// - `127.0.0.1:8000` / `8080`: Windows Desktop localhost
  /// - `10.0.2.2:8000`: Android Emulator host loopback
  static const List<String> defaultDiscoveryCandidates = [
    'http://127.0.0.1:8000',
    'http://127.0.0.1:8080',
    'http://10.0.2.2:8000',
  ];

  /// Parse raw SSE text blocks (`event: ...\ndata: {...}\n\n`) into typed frames.
  static List<StreamFrame> parseSseText(String rawText) {
    final normalized = rawText.replaceAll('\r\n', '\n');
    final blocks = normalized.split('\n\n');
    final frames = <StreamFrame>[];
    for (final block in blocks) {
      final trimmed = block.trim();
      if (trimmed.isEmpty) continue;
      final dataLines = <String>[];
      for (final line in trimmed.split('\n')) {
        if (line.startsWith('data: ')) {
          dataLines.add(line.substring(6));
        } else if (line.startsWith('data:')) {
          dataLines.add(line.substring(5).trimLeft());
        }
      }
      if (dataLines.isEmpty) continue;
      final decoded = jsonDecode(dataLines.join('\n')) as Map<String, dynamic>;
      frames.add(StreamFrame.fromJson(decoded));
    }
    return frames;
  }

  /// Probe candidate localhost / LAN endpoints and return the first healthy server URL.
  static Future<String?> discoverServer({
    List<String> candidates = defaultDiscoveryCandidates,
    Duration probeTimeout = const Duration(milliseconds: 900),
  }) async {
    for (final url in candidates) {
      final client = BaAgentApiClient(baseUrl: url, timeout: probeTimeout);
      try {
        final health = await client.checkHealth();
        if (health.status == 'ok') {
          return client.baseUrl;
        }
      } catch (_) {
        // Candidate unreachable; try next endpoint
      }
    }
    return null;
  }

  Future<Map<String, dynamic>> _getJson(String path) async {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    try {
      final req = await httpClient.getUrl(Uri.parse('$baseUrl$path')).timeout(timeout);
      final resp = await req.close().timeout(timeout);
      final body = await resp.transform(utf8.decoder).join().timeout(timeout);
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        throw HttpException('GET $path failed (${resp.statusCode}): $body');
      }
      return jsonDecode(body) as Map<String, dynamic>;
    } finally {
      httpClient.close(force: true);
    }
  }

  Future<Map<String, dynamic>> _postJson(
    String path,
    Map<String, dynamic> payload,
  ) async {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    try {
      final req = await httpClient.postUrl(Uri.parse('$baseUrl$path')).timeout(timeout);
      req.headers.contentType = ContentType.json;
      req.add(utf8.encode(jsonEncode(payload)));
      final resp = await req.close().timeout(timeout);
      final body = await resp.transform(utf8.decoder).join().timeout(timeout);
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        throw HttpException('POST $path failed (${resp.statusCode}): $body');
      }
      return jsonDecode(body) as Map<String, dynamic>;
    } finally {
      httpClient.close(force: true);
    }
  }

  Future<Map<String, dynamic>> _deleteJson(String path) async {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    try {
      final req = await httpClient.deleteUrl(Uri.parse('$baseUrl$path')).timeout(timeout);
      final resp = await req.close().timeout(timeout);
      final body = await resp.transform(utf8.decoder).join().timeout(timeout);
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        throw HttpException('DELETE $path failed (${resp.statusCode}): $body');
      }
      return jsonDecode(body) as Map<String, dynamic>;
    } finally {
      httpClient.close(force: true);
    }
  }

  Future<ServerHealthInfo> checkHealth() async {
    final data = await _getJson('/api/v1/health');
    return ServerHealthInfo.fromJson(data);
  }

  Future<List<DemoCapsule>> fetchDemos() async {
    final data = await _getJson('/api/v1/demos');
    final raw = (data['demos'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => DemoCapsule.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  Future<List<SemanticMetricItem>> fetchMetricDictionary() async {
    final data = await _getJson('/api/v1/metrics/dictionary');
    final raw = (data['metrics'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => SemanticMetricItem.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  Future<List<SessionSummary>> listSessions() async {
    final data = await _getJson('/api/v1/sessions');
    final raw = (data['sessions'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => SessionSummary.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  Future<SessionSummary> createSession({
    required String title,
    String industryDomain = 'cross_industry',
  }) async {
    final data = await _postJson('/api/v1/sessions', {
      'title': title,
      'industry_domain': industryDomain,
    });
    return SessionSummary.fromJson(data);
  }

  Future<Map<String, dynamic>> loadDemo({
    required String sessionId,
    required String demoId,
  }) {
    return _postJson('/api/v1/sessions/$sessionId/load-demo', {
      'demo_id': demoId,
    });
  }

  /// Fetch host LAN discovery details (shared Morphology A <-> B connection info).
  Future<Map<String, dynamic>> fetchSystemDiscovery() {
    return _getJson('/api/v1/system/discovery');
  }

  /// Fetch unified cross-device sync snapshot (tables, messages, pinned charts, exports, SHA-256 fingerprint).
  Future<SessionSyncSnapshot> fetchSessionSyncBundle(String sessionId) async {
    final data = await _getJson('/api/v1/sessions/$sessionId/sync-bundle');
    return SessionSyncSnapshot.fromJson(data);
  }

  /// Pin a chart to the shared SQLite Executive Pinboard (visible across Morphology A & B).
  Future<List<PinnedChartRecord>> addPinnedChart({
    required String sessionId,
    required PinnedChartRecord chart,
  }) async {
    final data = await _postJson(
      '/api/v1/sessions/$sessionId/pinned-charts/add',
      chart.toJson(),
    );
    final raw = (data['pinned_charts'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => PinnedChartRecord.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  /// Remove a pinned chart from the shared SQLite Executive Pinboard.
  Future<List<PinnedChartRecord>> removePinnedChart({
    required String sessionId,
    required String chartId,
  }) async {
    final data = await _deleteJson('/api/v1/sessions/$sessionId/pinned-charts/$chartId');
    final raw = (data['pinned_charts'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => PinnedChartRecord.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  /// Trigger 4-format deliverable generation (HTML / PDF / PPTX / Excel) on FastAPI backend.
  Future<List<ExportArtifactRecord>> createSessionExports({
    required String sessionId,
    String? title,
    bool includePdf = true,
    bool offlinePlotlyJs = true,
  }) async {
    final data = await _postJson('/api/v1/sessions/$sessionId/exports', {
      'title': ?title,
      'include_pdf': includePdf,
      'offline_plotlyjs': offlinePlotlyJs,
    });
    final raw = (data['exports'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => ExportArtifactRecord.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  /// List all previously exported artifacts for a session.
  Future<List<ExportArtifactRecord>> listSessionExports(String sessionId) async {
    final data = await _getJson('/api/v1/sessions/$sessionId/exports');
    final raw = (data['exports'] as List<dynamic>?) ?? const [];
    return raw
        .map((e) => ExportArtifactRecord.fromJson(Map<String, dynamic>.from(e as Map)))
        .toList();
  }

  /// Download an exported artifact to local storage and verify its SHA-256 checksum byte-for-byte.
  Future<ExportDownloadResult> downloadExportToFile({
    required ExportArtifactRecord artifact,
    required Directory outputDir,
  }) async {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    try {
      final uri = Uri.parse('$baseUrl/api/v1/exports/${artifact.exportId}/download');
      final req = await httpClient.getUrl(uri).timeout(timeout);
      final resp = await req.close().timeout(const Duration(seconds: 60));
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        final err = await resp.transform(utf8.decoder).join();
        throw HttpException('Download export failed (${resp.statusCode}): $err');
      }
      final chunks = <int>[];
      await for (final part in resp) {
        chunks.addAll(part);
      }
      if (!outputDir.existsSync()) {
        outputDir.createSync(recursive: true);
      }
      final safeName = artifact.filename.replaceAll(RegExp(r'[^A-Za-z0-9._-]'), '_');
      final outFile = File('${outputDir.path}${Platform.pathSeparator}$safeName');
      await outFile.writeAsBytes(chunks, flush: true);

      final computedSha = LocalPiiRedactor.sha256Bytes(chunks);
      final serverSha = (resp.headers.value('x-content-sha256') ?? artifact.sha256).toLowerCase();
      final verified = serverSha.length >= 16 &&
          (computedSha == serverSha || computedSha.startsWith(serverSha));
      return ExportDownloadResult(
        exportId: artifact.exportId,
        formatName: artifact.formatName,
        savedPath: outFile.path,
        byteLength: chunks.length,
        computedSha256: computedSha,
        serverSha256: serverSha,
        checksumVerified: verified,
      );
    } finally {
      httpClient.close(force: true);
    }
  }

  /// Upload a locally SHA-256 redacted CSV table to the FastAPI session workspace.
  Future<Map<String, dynamic>> uploadCsvText({
    required String sessionId,
    required String filename,
    required String csvText,
    bool autoRedact = false,
  }) async {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    final boundary = '----BaAgentFlutterBoundary${DateTime.now().microsecondsSinceEpoch}';
    try {
      final uri = Uri.parse('$baseUrl/api/v1/sessions/$sessionId/tables/upload');
      final req = await httpClient.postUrl(uri).timeout(timeout);
      req.headers.set(
        HttpHeaders.contentTypeHeader,
        'multipart/form-data; boundary=$boundary',
      );
      final sb = StringBuffer()
        ..write('--$boundary\r\n')
        ..write('Content-Disposition: form-data; name="auto_redact"\r\n\r\n')
        ..write('${autoRedact ? "true" : "false"}\r\n')
        ..write('--$boundary\r\n')
        ..write('Content-Disposition: form-data; name="file"; filename="$filename"\r\n')
        ..write('Content-Type: text/csv; charset=utf-8\r\n\r\n')
        ..write(csvText)
        ..write('\r\n--$boundary--\r\n');
      req.add(utf8.encode(sb.toString()));
      final resp = await req.close().timeout(timeout);
      final body = await resp.transform(utf8.decoder).join().timeout(timeout);
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        throw HttpException('Upload CSV failed (${resp.statusCode}): $body');
      }
      return jsonDecode(body) as Map<String, dynamic>;
    } finally {
      httpClient.close(force: true);
    }
  }

  /// Extract a structured financial table from a filing/chart screenshot via Gemini 4 Vision OCR.
  Future<VisionExtractSummary> extractFilingScreenshot({
    required String sessionId,
    List<int>? imageBytes,
    String filename = 'filing_screenshot.png',
    bool useDemoScreenshot = true,
    bool saveToSession = true,
  }) async {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    final boundary = '----BaAgentVisionBoundary${DateTime.now().microsecondsSinceEpoch}';
    try {
      final uri = Uri.parse('$baseUrl/api/v1/sessions/$sessionId/vision/extract');
      final req = await httpClient.postUrl(uri).timeout(timeout);
      req.headers.set(
        HttpHeaders.contentTypeHeader,
        'multipart/form-data; boundary=$boundary',
      );
      final bodyBytes = <int>[];
      void writeField(String name, String value) {
        bodyBytes.addAll(
          utf8.encode(
            '--$boundary\r\n'
            'Content-Disposition: form-data; name="$name"\r\n\r\n'
            '$value\r\n',
          ),
        );
      }

      writeField('use_demo_screenshot', (useDemoScreenshot || imageBytes == null) ? 'true' : 'false');
      writeField('save_to_session', saveToSession ? 'true' : 'false');
      if (imageBytes != null && !useDemoScreenshot) {
        bodyBytes.addAll(
          utf8.encode(
            '--$boundary\r\n'
            'Content-Disposition: form-data; name="file"; filename="$filename"\r\n'
            'Content-Type: image/png\r\n\r\n',
          ),
        );
        bodyBytes.addAll(imageBytes);
        bodyBytes.addAll(utf8.encode('\r\n'));
      }
      bodyBytes.addAll(utf8.encode('--$boundary--\r\n'));
      req.add(bodyBytes);
      final resp = await req.close().timeout(const Duration(seconds: 60));
      final body = await resp.transform(utf8.decoder).join().timeout(timeout);
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        throw HttpException('Vision extract failed (${resp.statusCode}): $body');
      }
      return VisionExtractSummary.fromJson(jsonDecode(body) as Map<String, dynamic>);
    } finally {
      httpClient.close(force: true);
    }
  }

  /// Synthesize an executive WAV voice briefing on the FastAPI backend (Gemini 3.8 TTS / offline studio WAV).
  Future<VoiceBriefingSummary> generateVoiceBriefing({
    required String sessionId,
    String? title,
    String? customScript,
    String voice = 'Kore',
  }) async {
    final data = await _postJson('/api/v1/sessions/$sessionId/voice/briefing', {
      'title': ?title,
      'custom_script': ?customScript,
      'voice': voice,
    });
    return VoiceBriefingSummary.fromJson(data);
  }

  /// Consume real-time Server-Sent Events (`text/event-stream`) from FastAPI.
  Stream<StreamFrame> streamAnalysis({
    required String sessionId,
    required String question,
    String? demoId,
  }) async* {
    final httpClient = HttpClient()..connectionTimeout = timeout;
    try {
      final uri = Uri.parse('$baseUrl/api/v1/sessions/$sessionId/analyze/stream');
      final req = await httpClient.postUrl(uri).timeout(timeout);
      req.headers.contentType = ContentType.json;
      req.headers.set(HttpHeaders.acceptHeader, 'text/event-stream');
      req.add(
        utf8.encode(
          jsonEncode({
            'question': question,
            'demo_id': ?demoId,
          }),
        ),
      );
      final resp = await req.close().timeout(timeout);
      if (resp.statusCode < 200 || resp.statusCode >= 300) {
        final err = await resp.transform(utf8.decoder).join();
        throw HttpException('SSE stream failed (${resp.statusCode}): $err');
      }

      var buffer = '';
      await for (final chunk in resp.transform(utf8.decoder)) {
        buffer += chunk.replaceAll('\r\n', '\n');
        while (buffer.contains('\n\n')) {
          final sepIdx = buffer.indexOf('\n\n');
          final block = buffer.substring(0, sepIdx);
          buffer = buffer.substring(sepIdx + 2);
          for (final frame in parseSseText('$block\n\n')) {
            yield frame;
          }
        }
      }
      if (buffer.trim().isNotEmpty) {
        for (final frame in parseSseText(buffer)) {
          yield frame;
        }
      }
    } finally {
      httpClient.close(force: true);
    }
  }
}
