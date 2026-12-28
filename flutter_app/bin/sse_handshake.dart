import 'dart:io';

import 'package:ba_agent_flutter/services/api_stream_client.dart';

/// Cross-runtime CLI verification probe used by TC-FLT-073 to validate live
/// Dart <-> Python FastAPI REST + SSE streaming handshake over localhost.
Future<void> main(List<String> args) async {
  if (args.isEmpty) {
    stderr.writeln('Usage: dart run bin/sse_handshake.dart <base_url>');
    exit(2);
  }
  final baseUrl = args.first;
  final discovered = await BaAgentApiClient.discoverServer(
    candidates: [baseUrl],
    probeTimeout: const Duration(seconds: 3),
  );
  if (discovered == null) {
    stderr.writeln('Failed to discover FastAPI server at $baseUrl');
    exit(1);
  }

  final client = BaAgentApiClient(baseUrl: discovered);
  final health = await client.checkHealth();
  final demos = await client.fetchDemos();
  final metrics = await client.fetchMetricDictionary();
  final sess = await client.createSession(title: 'Dart Live Handshake');
  await client.loadDemo(sessionId: sess.sessionId, demoId: 'store_anomaly_radar');

  final events = <String>[];
  String verdict = '';
  await for (final frame in client.streamAnalysis(
    sessionId: sess.sessionId,
    question: '使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图',
  )) {
    events.add(frame.event);
    if (frame.event == 'audit') {
      verdict = (frame.data['verdict'] ?? '').toString();
    }
  }

  stdout.writeln(
    '[DART_SSE_HANDSHAKE_OK] version=${health.version} demos=${demos.length} '
    'metrics=${metrics.length} verdict=$verdict events=${events.join(",")}',
  );
}
