import 'dart:convert';
import 'dart:io';

import 'package:ba_agent_flutter/main.dart';
import 'package:ba_agent_flutter/services/api_stream_client.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/utils/local_pii_redactor.dart';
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

  test('Pure-Dart SHA-256 matches FIPS 180-4 & local CSV PII redaction removes all plaintext', () {
    // Standard FIPS 180-4 test vector: sha256("abc")
    expect(
      LocalPiiRedactor.sha256Hex('abc'),
      'ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad',
    );

    const dirtyCsv = 'order_id,phone,email,net_amount\n'
        'O1,13800138000,alice@example.com,45.0\n'
        'O2,13912345678,bob@example.com,58.5\n';
    final scan = LocalPiiRedactor.scanCsv(dirtyCsv);
    expect(scan.hasPii, isTrue);
    expect(scan.findings.length, 2);

    final redacted = LocalPiiRedactor.redactCsv(dirtyCsv);
    expect(redacted.postScanPassed, isTrue);
    expect(redacted.valuesHashed, 4);
    expect(redacted.redactedCsv.contains('13800138000'), isFalse);
    expect(redacted.redactedCsv.contains('alice@example.com'), isFalse);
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
          'version': '2.8.0',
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

  testWidgets(
    'Morphology B v3.2.0 renders Cockpit, Advisor Multimodal+Voice, PII Wizard & Sync Center',
    (tester) async {
      final controller = WorkbenchController();
      await tester.pumpWidget(
        BaAgentFlutterApp(autoDiscover: false, controller: controller),
      );
      await tester.pumpAndSettle();

      // View 1: Executive Cockpit (industry chip switching + traffic-light alerts + chart toggle)
      expect(find.textContaining('BA-Agent Studio'), findsOneWidget);
      expect(find.text('Zero-PII'), findsOneWidget);
      expect(find.textContaining('CRITICAL'), findsWidgets);

      await tester.tap(find.byKey(const Key('chip_industry_SaaS订阅')));
      await tester.pumpAndSettle();
      expect(find.text('105.0%'), findsOneWidget);

      await tester.scrollUntilVisible(
        find.byKey(const Key('btn_switch_cockpit_chart')),
        200,
        scrollable: find.descendant(
          of: find.byKey(const Key('cockpit_list')),
          matching: find.byType(Scrollable),
        ).first,
      );
      await tester.ensureVisible(find.byKey(const Key('btn_switch_cockpit_chart')));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('btn_switch_cockpit_chart')));
      await tester.pumpAndSettle();
      expect(find.textContaining('散点图'), findsWidgets);

      // View 2: Streaming AI Advisor (code folding card + AUDIT_PASSED badge + v3.2.0 Vision & Voice)
      await tester.tap(find.text('AI 顾问'));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('btn_vision_ocr_demo')));
      await tester.pumpAndSettle();
      expect(find.textContaining('Vision OCR'), findsWidgets);

      await tester.tap(find.byKey(const Key('btn_voice_briefing')));
      await tester.pumpAndSettle();
      expect(find.textContaining('高管音频简报'), findsWidgets);

      await tester.tap(find.byKey(const Key('btn_run_stream')));
      await tester.pumpAndSettle();
      await tester.scrollUntilVisible(
        find.textContaining('AUDIT_PASSED'),
        150,
        scrollable: find.descendant(
          of: find.byKey(const Key('advisor_stream_list')),
          matching: find.byType(Scrollable),
        ).first,
      );
      expect(find.textContaining('AUDIT_PASSED'), findsWidgets);
      expect(find.textContaining('透明执行代码'), findsOneWidget);

      // View 3: Mobile Data Import & Local SHA-256 PII Redaction Wizard
      await tester.tap(find.text('隐私导入'));
      await tester.pumpAndSettle();
      await tester.tap(find.byKey(const Key('btn_local_pii_scan')));
      await tester.pumpAndSettle();
      expect(find.textContaining('拦截预警'), findsOneWidget);

      await tester.tap(find.byKey(const Key('btn_local_sha256_redact')));
      await tester.pumpAndSettle();
      expect(find.textContaining('Zero-PII 门控复核通过'), findsOneWidget);
      expect(find.textContaining('脱敏完成'), findsOneWidget);

      // View 4 (v3.0.0): Cross-Device Sync, Shared Pinboard & 4-Format Deliverable Center
      await tester.tap(find.text('互通交付'));
      await tester.pumpAndSettle();
      expect(find.textContaining('双端同步高管看板'), findsOneWidget);
      expect(find.textContaining('四格式商业汇报交付中心'), findsOneWidget);

      final initialPinCount = controller.pinnedCharts.length;
      await tester.tap(find.byKey(const Key('btn_pin_sample_chart')));
      await tester.pumpAndSettle();
      expect(controller.pinnedCharts.length, initialPinCount + 1);
      expect(find.textContaining('移动端钉选'), findsWidgets);

      await tester.enterText(find.byKey(const Key('input_new_session_title')), '跨端双屏测试会话');
      await tester.tap(find.byKey(const Key('btn_create_session')));
      await tester.pumpAndSettle();
      expect(find.textContaining('跨端双屏测试会话'), findsWidgets);
    },
  );
}
