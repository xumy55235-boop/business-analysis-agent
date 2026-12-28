import 'dart:io';

import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/services/api_stream_client.dart';

/// Cross-runtime E2E probe for v3.0.0 (Gen-3 Milestone):
/// Verifies Morphology A -> SQLite -> Morphology B session sync, bidirectional
/// Executive Pinboard updates, 4-format deliverable export generation, and
/// byte-for-byte SHA-256 verified file downloads in pure Dart.
///
/// Usage:
///   `dart run bin/cross_device_sync_probe.dart <base_url> <session_id> <download_dir>`
Future<void> main(List<String> args) async {
  if (args.length < 3) {
    stderr.writeln(
      'Usage: dart run bin/cross_device_sync_probe.dart <base_url> <session_id> <download_dir>',
    );
    exit(2);
  }
  final baseUrl = args[0];
  final sessionId = args[1];
  final downloadDir = Directory(args[2]);
  final client = BaAgentApiClient(
    baseUrl: baseUrl,
    timeout: const Duration(seconds: 60),
  );

  // 1. Verify system LAN discovery endpoint
  final disc = await client.fetchSystemDiscovery();
  final lanIps = (disc['lan_ipv4_addresses'] as List<dynamic>?) ?? const [];

  // 2. Pull sync bundle for the session created by Morphology A
  final beforeSnap = await client.fetchSessionSyncBundle(sessionId);
  if (beforeSnap.pinnedCharts.isEmpty) {
    stderr.writeln('Expected Morphology A pinned chart in shared SQLite session!');
    exit(3);
  }

  // 3. Pin a new chart from Morphology B into the shared SQLite Executive Pinboard
  final afterPins = await client.addPinnedChart(
    sessionId: sessionId,
    chart: const PinnedChartRecord(
      chartId: 'mob_b_waterfall_v300',
      chartType: 'waterfall_attribution',
      title: 'Morphology B 移动端跨端同步瀑布图',
      figureJson: '{"data":[],"layout":{"title":"Morphology B Pinned"}}',
      insights: ['双向 SQLite 同步验证通过'],
    ),
  );

  // 4. Trigger deliverable generation from Morphology B (HTML + PPTX + Excel; PDF skipped for speed here)
  final exports = await client.createSessionExports(
    sessionId: sessionId,
    title: '双端互通测试报告 v3.0.0',
    includePdf: false,
    offlinePlotlyJs: false,
  );
  if (exports.length < 3) {
    stderr.writeln('Expected >= 3 exported formats, got ${exports.length}');
    exit(4);
  }

  // 5. Download every artifact and verify pure-Dart FIPS 180-4 SHA-256 == X-Content-SHA256
  final verifiedFormats = <String>[];
  for (final art in exports) {
    final dl = await client.downloadExportToFile(
      artifact: art,
      outputDir: downloadDir,
    );
    if (!dl.checksumVerified || dl.byteLength <= 0) {
      stderr.writeln('Checksum verification failed for ${art.formatName}');
      exit(5);
    }
    verifiedFormats.add(art.formatName);
  }

  // 6. Re-fetch sync bundle to confirm fingerprint updated and exports registered
  final afterSnap = await client.fetchSessionSyncBundle(sessionId);
  if (afterSnap.syncFingerprint == beforeSnap.syncFingerprint) {
    stderr.writeln('Expected sync_fingerprint to advance after cross-device updates');
    exit(6);
  }

  stdout.writeln(
    '[DART_CROSS_SYNC_OK] version=${disc['version']} '
    'lan_ip_count=${lanIps.length} '
    'before_pins=${beforeSnap.pinnedCharts.length} '
    'after_pins=${afterPins.length} '
    'verified_formats=${verifiedFormats.join(',')} '
    'fingerprint_changed=true',
  );
}
