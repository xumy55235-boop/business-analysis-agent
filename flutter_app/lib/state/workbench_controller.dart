import 'dart:io';

import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/services/api_stream_client.dart';
import 'package:material_ui/material_ui.dart';

enum ConnectionMode { discovering, live, offlineDemo }

/// Reactive state controller powering Morphology B (Windows + Android Flutter App, v3.0.0).
/// Supports cross-device SQLite session sync, bidirectional Executive Pinboard,
/// and 4-format deliverable export + SHA-256 verified local downloads.
class WorkbenchController extends ChangeNotifier {
  WorkbenchController({this.discoveryCandidates = BaAgentApiClient.defaultDiscoveryCandidates});

  final List<String> discoveryCandidates;

  ThemeMode themeMode = ThemeMode.light;
  ConnectionMode connectionMode = ConnectionMode.offlineDemo;
  String? serverUrl;
  ServerHealthInfo health = OfflineDemoFixtures.health;
  List<DemoCapsule> demos = OfflineDemoFixtures.demos;
  List<SemanticMetricItem> metrics = OfflineDemoFixtures.metrics;
  List<SessionSummary> sessions = const [];
  String? activeSessionId;
  SessionSyncSnapshot? activeSessionSync;
  List<PinnedChartRecord> pinnedCharts = OfflineDemoFixtures.offlinePinnedCharts;
  List<ExportArtifactRecord> sessionExports = OfflineDemoFixtures.offlineExports;
  Map<String, ExportDownloadResult> downloadedExports = {};
  List<String> lanAddresses = const ['127.0.0.1'];
  List<StreamFrame> streamFrames = const [];
  bool isStreaming = false;
  bool isSyncing = false;
  bool isExporting = false;
  bool isRunningMultimodal = false;
  VisionExtractSummary? lastVisionResult;
  VoiceBriefingSummary? lastVoiceBriefing;
  String? statusNotice;

  void toggleTheme() {
    themeMode = themeMode == ThemeMode.dark ? ThemeMode.light : ThemeMode.dark;
    notifyListeners();
  }

  /// Auto-discover local/LAN FastAPI server, gracefully falling back to Offline Demo Mode.
  Future<void> bootstrap({bool autoDiscover = true}) async {
    if (!autoDiscover) {
      activateOfflineDemo('已启用离线演示模式（Zero-PII 本地基准）');
      return;
    }
    connectionMode = ConnectionMode.discovering;
    statusNotice = '正在自动发现本地 / 局域网 FastAPI 服务...';
    notifyListeners();

    final found = await BaAgentApiClient.discoverServer(
      candidates: discoveryCandidates,
      probeTimeout: const Duration(milliseconds: 500),
    );
    if (found != null) {
      await connectToServer(found);
    } else {
      activateOfflineDemo('未检测到本地 FastAPI 服务，已自动切换至离线演示模式');
    }
  }

  void activateOfflineDemo([String? reason]) {
    connectionMode = ConnectionMode.offlineDemo;
    serverUrl = null;
    health = OfflineDemoFixtures.health;
    demos = OfflineDemoFixtures.demos;
    metrics = OfflineDemoFixtures.metrics;
    sessions = const [
      SessionSummary(
        sessionId: 'offline_demo_session',
        title: '离线演示工作区 (Zero-PII)',
        industryDomain: 'visual_anomaly_radar',
        updatedAt: 'local',
        pinnedChartCount: 2,
      ),
    ];
    activeSessionId = 'offline_demo_session';
    pinnedCharts = List<PinnedChartRecord>.from(OfflineDemoFixtures.offlinePinnedCharts);
    sessionExports = List<ExportArtifactRecord>.from(OfflineDemoFixtures.offlineExports);
    activeSessionSync = SessionSyncSnapshot(
      sessionId: 'offline_demo_session',
      title: '离线演示工作区 (Zero-PII)',
      industryDomain: 'visual_anomaly_radar',
      updatedAt: 'local',
      syncFingerprint: 'offline_zero_pii_preview_snapshot_v300',
      tableCount: 1,
      messages: const [],
      pinnedCharts: pinnedCharts,
      exports: sessionExports,
    );
    lanAddresses = const ['127.0.0.1'];
    statusNotice = reason ?? '离线演示模式已就绪';
    notifyListeners();
  }

  Future<bool> connectToServer(String url) async {
    final client = BaAgentApiClient(baseUrl: url);
    try {
      final h = await client.checkHealth();
      final d = await client.fetchDemos();
      final m = await client.fetchMetricDictionary();
      var s = await client.listSessions();
      if (s.isEmpty) {
        final created = await client.createSession(title: 'Flutter 跨端分析会话');
        s = [created];
      }
      try {
        final disc = await client.fetchSystemDiscovery();
        lanAddresses = ((disc['lan_ipv4_addresses'] as List<dynamic>?) ?? const ['127.0.0.1'])
            .map((e) => e.toString())
            .toList();
      } catch (_) {
        lanAddresses = const ['127.0.0.1'];
      }
      serverUrl = client.baseUrl;
      health = h;
      demos = d;
      metrics = m;
      sessions = s;
      activeSessionId = s.first.sessionId;
      connectionMode = ConnectionMode.live;
      statusNotice = '已连接 FastAPI (${h.version}) @ ${client.baseUrl}';
      await refreshActiveSessionSync();
      return true;
    } catch (e) {
      activateOfflineDemo('连接 $url 失败，已回退离线演示模式 ($e)');
      return false;
    }
  }

  /// Pull latest SQLite session list + active session tables/messages/pinboard/exports.
  Future<void> refreshActiveSessionSync() async {
    if (connectionMode != ConnectionMode.live || serverUrl == null || activeSessionId == null) {
      notifyListeners();
      return;
    }
    isSyncing = true;
    notifyListeners();
    final client = BaAgentApiClient(baseUrl: serverUrl!);
    try {
      sessions = await client.listSessions();
      final snap = await client.fetchSessionSyncBundle(activeSessionId!);
      activeSessionSync = snap;
      pinnedCharts = snap.pinnedCharts;
      sessionExports = snap.exports;
      statusNotice =
          '双端同步已更新 · 指纹 ${snap.syncFingerprint.substring(0, 10)} (看板 ${pinnedCharts.length} 图 / 交付物 ${sessionExports.length} 份)';
    } catch (e) {
      statusNotice = '同步会话快照失败：$e';
    } finally {
      isSyncing = false;
      notifyListeners();
    }
  }

  Future<void> switchSession(String sessionId) async {
    activeSessionId = sessionId;
    streamFrames = const [];
    notifyListeners();
    await refreshActiveSessionSync();
  }

  Future<void> createNewSession(String title) async {
    final cleanTitle = title.trim().isEmpty ? '跨端商业分析会话' : title.trim();
    if (connectionMode != ConnectionMode.live || serverUrl == null) {
      final localId = 'offline_${DateTime.now().millisecondsSinceEpoch}';
      final created = SessionSummary(
        sessionId: localId,
        title: cleanTitle,
        industryDomain: 'cross_industry',
        updatedAt: 'local',
        pinnedChartCount: 0,
      );
      sessions = [created, ...sessions];
      activeSessionId = localId;
      statusNotice = '离线模式新建会话：$cleanTitle';
      notifyListeners();
      return;
    }
    final client = BaAgentApiClient(baseUrl: serverUrl!);
    final created = await client.createSession(title: cleanTitle);
    activeSessionId = created.sessionId;
    await refreshActiveSessionSync();
  }

  Future<void> pinChartToBoard(PinnedChartRecord chart) async {
    if (connectionMode != ConnectionMode.live || serverUrl == null || activeSessionId == null) {
      pinnedCharts = [
        ...pinnedCharts.where((c) => c.chartId != chart.chartId),
        chart,
      ];
      statusNotice = '已钉选「${chart.title}」到本地离线看板';
      notifyListeners();
      return;
    }
    final client = BaAgentApiClient(baseUrl: serverUrl!);
    pinnedCharts = await client.addPinnedChart(sessionId: activeSessionId!, chart: chart);
    await refreshActiveSessionSync();
  }

  Future<void> unpinChartFromBoard(String chartId) async {
    if (connectionMode != ConnectionMode.live || serverUrl == null || activeSessionId == null) {
      pinnedCharts = pinnedCharts.where((c) => c.chartId != chartId).toList();
      statusNotice = '已移除离线看板图表 $chartId';
      notifyListeners();
      return;
    }
    final client = BaAgentApiClient(baseUrl: serverUrl!);
    pinnedCharts = await client.removePinnedChart(sessionId: activeSessionId!, chartId: chartId);
    await refreshActiveSessionSync();
  }

  Future<void> triggerFourFormatExport({bool includePdf = true}) async {
    isExporting = true;
    notifyListeners();
    try {
      if (connectionMode != ConnectionMode.live || serverUrl == null || activeSessionId == null) {
        sessionExports = List<ExportArtifactRecord>.from(OfflineDemoFixtures.offlineExports);
        statusNotice = '离线模式预览：连接 FastAPI 后可实时生成 HTML / PDF / PPTX / Excel 四格式交付包';
        return;
      }
      final client = BaAgentApiClient(
        baseUrl: serverUrl!,
        timeout: const Duration(seconds: 60),
      );
      final generated = await client.createSessionExports(
        sessionId: activeSessionId!,
        includePdf: includePdf,
      );
      sessionExports = generated;
      statusNotice = '四格式商业报告生成完成（共 ${generated.length} 份文件，Zero-PII 审计放行）';
      await refreshActiveSessionSync();
    } catch (e) {
      statusNotice = '生成报告失败：$e';
    } finally {
      isExporting = false;
      notifyListeners();
    }
  }

  Future<ExportDownloadResult?> downloadAndVerifyExport(
    ExportArtifactRecord artifact, {
    Directory? targetDir,
  }) async {
    if (connectionMode != ConnectionMode.live || serverUrl == null) {
      statusNotice = '离线演示文件 ${artifact.filename}：连接 FastAPI 后可下载真机副本并验真 SHA-256';
      notifyListeners();
      return null;
    }
    final client = BaAgentApiClient(
      baseUrl: serverUrl!,
      timeout: const Duration(seconds: 60),
    );
    final dir = targetDir ??
        Directory('${Directory.systemTemp.path}${Platform.pathSeparator}ba_agent_downloads');
    final res = await client.downloadExportToFile(artifact: artifact, outputDir: dir);
    downloadedExports = {...downloadedExports, artifact.exportId: res};
    statusNotice = res.checksumVerified
        ? '已下载 ${artifact.formatName.toUpperCase()} (${res.byteLength}B) · SHA-256 逐字节验真通过 → ${res.savedPath}'
        : '下载完成但校验不匹配：${res.savedPath}';
    notifyListeners();
    return res;
  }

  Future<void> runAnalysis({
    required String question,
    String? demoId,
  }) async {
    if (question.trim().isEmpty) return;
    isStreaming = true;
    streamFrames = <StreamFrame>[];
    notifyListeners();

    if (connectionMode == ConnectionMode.live &&
        serverUrl != null &&
        activeSessionId != null) {
      final client = BaAgentApiClient(baseUrl: serverUrl!);
      try {
        if (demoId != null) {
          await client.loadDemo(sessionId: activeSessionId!, demoId: demoId);
        }
        await for (final frame in client.streamAnalysis(
          sessionId: activeSessionId!,
          question: question,
          demoId: demoId,
        )) {
          streamFrames = [...streamFrames, frame];
          notifyListeners();
        }
        await refreshActiveSessionSync();
      } catch (e) {
        statusNotice = '流式分析中断：$e';
      } finally {
        isStreaming = false;
        notifyListeners();
      }
      return;
    }

    // Offline demo replay mode
    for (final frame in OfflineDemoFixtures.buildOfflineReplayFrames(question)) {
      streamFrames = [...streamFrames, frame];
      notifyListeners();
    }
    isStreaming = false;
    notifyListeners();
  }

  /// Trigger Gemini 4 Vision Multimodal financial filing OCR + Python sandbox cross-verification.
  Future<void> runVisionOcrDemo() async {
    isRunningMultimodal = true;
    notifyListeners();
    try {
      if (connectionMode == ConnectionMode.live &&
          serverUrl != null &&
          activeSessionId != null) {
        final client = BaAgentApiClient(
          baseUrl: serverUrl!,
          timeout: const Duration(seconds: 60),
        );
        lastVisionResult = await client.extractFilingScreenshot(
          sessionId: activeSessionId!,
          useDemoScreenshot: true,
        );
        statusNotice =
            '多模态财报识图完成 (${lastVisionResult!.engineMode}) · 已核验 ${lastVisionResult!.rowCount} 行数据';
        await refreshActiveSessionSync();
      } else {
        lastVisionResult = const VisionExtractSummary(
          datasetId: 'synth_filing_screenshot_v32',
          engineMode: 'offline_png_structured_ocr',
          modelUsed: 'gemini-4-carbon',
          rowCount: 5,
          verifiedMetrics: {
            'total_revenue_mn': 41598.0,
            'avg_gross_margin_pct': 62.07,
            'yoy_revenue_growth_pct': 34.0,
            'accounting_closed': true,
          },
          summaryMarkdown:
              '【离线视觉识表演示】提取 5 季度合成财报截图：总营收 41,598.0M，毛利率 62.07%，YoY +34.0%，沙箱勾稽闭环 PASSED。',
          zeroPiiPassed: true,
        );
        statusNotice = '离线多模态视觉识表演示完成（Zero-PII PASSED）';
      }
    } catch (e) {
      statusNotice = '财报截图识读失败：$e';
    } finally {
      isRunningMultimodal = false;
      notifyListeners();
    }
  }

  /// Synthesize an executive voice briefing WAV script & audio deliverable.
  Future<void> generateExecutiveVoiceBriefing() async {
    isRunningMultimodal = true;
    notifyListeners();
    try {
      if (connectionMode == ConnectionMode.live &&
          serverUrl != null &&
          activeSessionId != null) {
        final client = BaAgentApiClient(
          baseUrl: serverUrl!,
          timeout: const Duration(seconds: 60),
        );
        lastVoiceBriefing = await client.generateVoiceBriefing(
          sessionId: activeSessionId!,
        );
        statusNotice =
            '高管语音简报 WAV 已合成 (${lastVoiceBriefing!.durationSeconds}s · ${lastVoiceBriefing!.engineMode})';
        await refreshActiveSessionSync();
      } else {
        lastVoiceBriefing = const VoiceBriefingSummary(
          exportId: 'offline_wav',
          filename: 'executive_briefing_v3.2.0.wav',
          downloadUrl: '/api/v1/exports/offline_wav/download',
          durationSeconds: 2.1,
          sizeBytes: 100844,
          sha256: 'offline_voice_briefing_preview',
          engineMode: 'offline_studio_wav_fallback',
          modelUsed: 'gemini-3.8-flash-tts',
          scriptText:
              '高管商业语音简报：180店双引擎异常雷达健康分 93.67，锁定 6 家 CRITICAL 倒挂门店，What-If 组合策略可增厚净利 37.3 万元，Zero-PII 审计通过。',
          zeroPiiPassed: true,
        );
        statusNotice = '离线高管语音简报脚本已生成（连接 FastAPI 可播放真机 WAV）';
      }
    } catch (e) {
      statusNotice = '语音简报合成失败：$e';
    } finally {
      isRunningMultimodal = false;
      notifyListeners();
    }
  }
}
