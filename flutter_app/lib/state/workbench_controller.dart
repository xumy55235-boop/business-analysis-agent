import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/services/api_stream_client.dart';
import 'package:material_ui/material_ui.dart';

enum ConnectionMode { discovering, live, offlineDemo }

/// Reactive state controller powering Morphology B (Windows + Android Flutter App).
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
  List<StreamFrame> streamFrames = const [];
  bool isStreaming = false;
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
        pinnedChartCount: 0,
      ),
    ];
    activeSessionId = 'offline_demo_session';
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
      serverUrl = client.baseUrl;
      health = h;
      demos = d;
      metrics = m;
      sessions = s;
      activeSessionId = s.first.sessionId;
      connectionMode = ConnectionMode.live;
      statusNotice = '已连接 FastAPI (${h.version}) @ ${client.baseUrl}';
      notifyListeners();
      return true;
    } catch (e) {
      activateOfflineDemo('连接 $url 失败，已回退离线演示模式 ($e)');
      return false;
    }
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
}
