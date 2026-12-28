import 'dart:convert';
import 'dart:io';

import 'package:ba_agent_flutter/main.dart';
import 'package:ba_agent_flutter/services/api_stream_client.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  test('SSE parser decodes multi-event chunked stream frames cleanly', () {
    const rawSse = '''
event: plan
data: {"event":"plan","seq":1,"timestamp":"2026-12-28T04:00:00Z","data":{"industry_domain":"visual_anomaly_radar"}}

event: audit
data: {"event":"audit","seq":2,"timestamp":"2026-12-28T04:00:01Z","data":{"verdict":"AUDIT_PASSED"}}

event: done
data: {"event":"done","seq":3,"timestamp":"2026-12-28T04:00:02Z","data":{"chart_count":1}}

''';
    final frames = BaAgentApiClient.parseSseText(rawSse);
    expect(frames.length, 3);
    expect(frames.map((f) => f.event).toList(), ['plan', 'audit', 'done']);
    expect(frames[1].data['verdict'], 'AUDIT_PASSED');
  });

  test('BaAgentApiClient talks REST + SSE + discovery against real HTTP server', () async {
    final prevOverrides = HttpOverrides.current;
    HttpOverrides.global = null;
    final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
    server.listen((req) async {
      if (req.uri.path == '/api/v1/health') {
        req.response.headers.contentType = ContentType.json;
        req.response.write(jsonEncode({
          'status': 'ok',
          'version': '2.6.0',
          'zero_pii_redline': true,
          'supported_chart_types': ['store_scatter', 'waterfall_attribution'],
          'semantic_metric_count': 15,
          'demo_count': 8,
          'gemini_models': {
            'planner': 'gemini-4-carbon',
            'coder': 'gemini-4-argon',
            'fast': 'gemini-4-hydrogen',
          },
        }));
      } else if (req.uri.path == '/api/v1/sessions/s1/analyze/stream') {
        req.response.headers.set('content-type', 'text/event-stream');
        req.response.write(
          'event: plan\ndata: {"event":"plan","seq":1,"timestamp":"t","data":{"industry_domain":"chain_retail_fb"}}\n\n',
        );
        req.response.write(
          'event: audit\ndata: {"event":"audit","seq":2,"timestamp":"t","data":{"verdict":"AUDIT_PASSED"}}\n\n',
        );
        req.response.write(
          'event: done\ndata: {"event":"done","seq":3,"timestamp":"t","data":{"audit_verdict":"AUDIT_PASSED"}}\n\n',
        );
      }
      await req.response.close();
    });

    try {
      final baseUrl = 'http://127.0.0.1:${server.port}';
      final found = await BaAgentApiClient.discoverServer(
        candidates: ['http://127.0.0.1:1', baseUrl],
      );
      expect(found, baseUrl);

      final client = BaAgentApiClient(baseUrl: baseUrl);
      final health = await client.checkHealth();
      expect(health.status, 'ok');
      expect(health.zeroPiiRedline, isTrue);

      final frames = await client
          .streamAnalysis(sessionId: 's1', question: '测试流')
          .toList();
      expect(frames.map((f) => f.event).toList(), ['plan', 'audit', 'done']);
    } finally {
      await server.close(force: true);
      HttpOverrides.global = prevOverrides;
    }
  });

  testWidgets('BaAgentFlutterApp renders shell, toggles theme & replays offline demo stream',
      (tester) async {
    final controller = WorkbenchController();
    await tester.pumpWidget(
      BaAgentFlutterApp(autoDiscover: false, controller: controller),
    );
    await tester.pumpAndSettle();

    expect(find.textContaining('BA-Agent Studio'), findsOneWidget);
    expect(find.text('Zero-PII'), findsOneWidget);
    expect(controller.connectionMode, ConnectionMode.offlineDemo);

    // Toggle light -> dark theme
    expect(controller.themeMode, ThemeMode.light);
    await tester.tap(find.byKey(const Key('btn_theme_toggle')));
    await tester.pumpAndSettle();
    expect(controller.themeMode, ThemeMode.dark);

    // Trigger offline demo analysis stream
    await controller.runAnalysis(question: '巡检门店异常');
    await tester.pumpAndSettle();
    expect(controller.streamFrames.length, 5);
    expect(controller.streamFrames.last.event, 'done');
  });
}
