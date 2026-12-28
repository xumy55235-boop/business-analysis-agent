import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  runApp(const BaAgentFlutterApp());
}

class BaAgentFlutterApp extends StatefulWidget {
  const BaAgentFlutterApp({
    super.key,
    this.autoDiscover = true,
    this.controller,
  });

  final bool autoDiscover;
  final WorkbenchController? controller;

  @override
  State<BaAgentFlutterApp> createState() => _BaAgentFlutterAppState();
}

class _BaAgentFlutterAppState extends State<BaAgentFlutterApp> {
  late final WorkbenchController _controller;
  late final bool _ownsController;

  @override
  void initState() {
    super.initState();
    _ownsController = widget.controller == null;
    _controller = widget.controller ?? WorkbenchController();
    _controller.bootstrap(autoDiscover: widget.autoDiscover);
  }

  @override
  void dispose() {
    if (_ownsController) {
      _controller.dispose();
    }
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: _controller,
      builder: (context, _) {
        return MaterialApp(
          title: 'BA-Agent Studio (形态 B · v2.6.0)',
          debugShowCheckedModeBanner: false,
          theme: ExecutiveTheme.light(),
          darkTheme: ExecutiveTheme.dark(),
          themeMode: _controller.themeMode,
          home: MorphologyBHomeShell(controller: _controller),
        );
      },
    );
  }
}

class MorphologyBHomeShell extends StatefulWidget {
  const MorphologyBHomeShell({super.key, required this.controller});

  final WorkbenchController controller;

  @override
  State<MorphologyBHomeShell> createState() => _MorphologyBHomeShellState();
}

class _MorphologyBHomeShellState extends State<MorphologyBHomeShell> {
  int _selectedNavIndex = 0;
  final TextEditingController _questionController = TextEditingController(
    text: '使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图',
  );
  final TextEditingController _serverUrlController = TextEditingController(
    text: 'http://127.0.0.1:8000',
  );

  @override
  void dispose() {
    _questionController.dispose();
    _serverUrlController.dispose();
    super.dispose();
  }

  Future<void> _showServerConnectDialog() async {
    await showDialog<void>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('连接本地 / 局域网 FastAPI 服务'),
        content: TextField(
          controller: _serverUrlController,
          decoration: const InputDecoration(
            labelText: 'FastAPI 服务地址',
            hintText: 'http://127.0.0.1:8000 或 http://192.168.x.x:8000',
            border: OutlineInputBorder(),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () {
              widget.controller.activateOfflineDemo('已手动切换至离线演示模式');
              Navigator.of(ctx).pop();
            },
            child: const Text('离线演示模式'),
          ),
          FilledButton(
            onPressed: () async {
              Navigator.of(ctx).pop();
              await widget.controller.connectToServer(_serverUrlController.text.trim());
            },
            child: const Text('连接并校验'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final ctrl = widget.controller;
    final width = MediaQuery.sizeOf(context).width;
    final useRail = ExecutiveTheme.isDesktop(width) || ExecutiveTheme.isTablet(width);

    final bodyContent = IndexedStack(
      index: _selectedNavIndex,
      children: [
        _buildOverviewPane(ctrl),
        _buildStreamConsolePane(ctrl),
        _buildMetricDictionaryPane(ctrl),
      ],
    );

    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            const Flexible(
              child: Text(
                'BA-Agent Studio · 形态 B (v2.6.0)',
                overflow: TextOverflow.ellipsis,
              ),
            ),
            const SizedBox(width: 8),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 3),
              decoration: BoxDecoration(
                color: ExecutiveTheme.emerald.withValues(alpha: 0.22),
                borderRadius: BorderRadius.circular(999),
                border: Border.all(color: ExecutiveTheme.emerald),
              ),
              child: const Text(
                'Zero-PII',
                style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold),
              ),
            ),
          ],
        ),
        actions: [
          IconButton(
            key: const Key('btn_server_connect'),
            tooltip: '连接 FastAPI 服务',
            icon: Icon(
              ctrl.connectionMode == ConnectionMode.live
                  ? Icons.cloud_done
                  : Icons.cloud_off,
            ),
            onPressed: _showServerConnectDialog,
          ),
          IconButton(
            key: const Key('btn_theme_toggle'),
            tooltip: '切换深浅主题',
            icon: Icon(
              ctrl.themeMode == ThemeMode.dark ? Icons.light_mode : Icons.dark_mode,
            ),
            onPressed: ctrl.toggleTheme,
          ),
        ],
      ),
      body: Row(
        children: [
          if (useRail)
            NavigationRail(
              selectedIndex: _selectedNavIndex,
              onDestinationSelected: (i) => setState(() => _selectedNavIndex = i),
              labelType: NavigationRailLabelType.all,
              destinations: const [
                NavigationRailDestination(
                  icon: Icon(Icons.dashboard_outlined),
                  selectedIcon: Icon(Icons.dashboard),
                  label: Text('驾驶舱'),
                ),
                NavigationRailDestination(
                  icon: Icon(Icons.stream_outlined),
                  selectedIcon: Icon(Icons.stream),
                  label: Text('SSE 流'),
                ),
                NavigationRailDestination(
                  icon: Icon(Icons.menu_book_outlined),
                  selectedIcon: Icon(Icons.menu_book),
                  label: Text('指标词典'),
                ),
              ],
            ),
          Expanded(child: bodyContent),
        ],
      ),
      bottomNavigationBar: useRail
          ? null
          : NavigationBar(
              selectedIndex: _selectedNavIndex,
              onDestinationSelected: (i) => setState(() => _selectedNavIndex = i),
              destinations: const [
                NavigationDestination(icon: Icon(Icons.dashboard), label: '驾驶舱'),
                NavigationDestination(icon: Icon(Icons.stream), label: 'SSE 流'),
                NavigationDestination(icon: Icon(Icons.menu_book), label: '指标词典'),
              ],
            ),
    );
  }

  Widget _buildOverviewPane(WorkbenchController ctrl) {
    final isLive = ctrl.connectionMode == ConnectionMode.live;
    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: ListTile(
            leading: Icon(
              isLive ? Icons.check_circle : Icons.offline_bolt,
              color: isLive ? ExecutiveTheme.emerald : ExecutiveTheme.amber,
            ),
            title: Text(isLive ? '已连接实时 FastAPI 服务' : '离线演示模式（支持一键切换实时服务）'),
            subtitle: Text(ctrl.statusNotice ?? '就绪'),
            trailing: FilledButton.tonal(
              onPressed: _showServerConnectDialog,
              child: const Text('配置服务'),
            ),
          ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 12,
          runSpacing: 12,
          children: [
            _kpiTile('核心引擎版本', ctrl.health.version),
            _kpiTile('支持 Plotly 图表', '${ctrl.health.supportedChartTypes.length} 类'),
            _kpiTile('企业指标词典', '${ctrl.health.semanticMetricCount} 项'),
            _kpiTile('Gemini 4 主规划', ctrl.health.plannerModel),
          ],
        ),
        const SizedBox(height: 16),
        const Text(
          '五大行业一键演示舱',
          style: TextStyle(fontSize: 15, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        ...ctrl.demos.map(
          (d) => Card(
            child: ListTile(
              title: Text(d.title),
              subtitle: Text(d.industryDomain),
              trailing: const Icon(Icons.play_arrow),
              onTap: () {
                _questionController.text = d.defaultQuestion;
                setState(() => _selectedNavIndex = 1);
                ctrl.runAnalysis(question: d.defaultQuestion, demoId: d.demoId);
              },
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildStreamConsolePane(WorkbenchController ctrl) {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        children: [
          Row(
            children: [
              Expanded(
                child: TextField(
                  key: const Key('input_question'),
                  controller: _questionController,
                  decoration: const InputDecoration(
                    labelText: '输入商业分析指令（SSE 实时流式推送）',
                    border: OutlineInputBorder(),
                  ),
                ),
              ),
              const SizedBox(width: 10),
              FilledButton.icon(
                key: const Key('btn_run_stream'),
                onPressed: ctrl.isStreaming
                    ? null
                    : () => ctrl.runAnalysis(question: _questionController.text),
                icon: const Icon(Icons.send),
                label: Text(ctrl.isStreaming ? '推演中...' : '发送分析'),
              ),
            ],
          ),
          const SizedBox(height: 12),
          Expanded(
            child: ctrl.streamFrames.isEmpty
                ? const Center(
                    child: Text('点击“发送分析”或选择演示舱，实时查看 plan/code/audit/chart/report 逐帧流。'),
                  )
                : ListView.builder(
                    itemCount: ctrl.streamFrames.length,
                    itemBuilder: (context, idx) => _buildFrameCard(ctrl.streamFrames[idx]),
                  ),
          ),
        ],
      ),
    );
  }

  Widget _buildFrameCard(StreamFrame frame) {
    final badgeColor = frame.event == 'audit'
        ? ExecutiveTheme.emerald
        : frame.event == 'error'
            ? ExecutiveTheme.coral
            : ExecutiveTheme.sky;
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                  decoration: BoxDecoration(
                    color: badgeColor.withValues(alpha: 0.16),
                    borderRadius: BorderRadius.circular(6),
                  ),
                  child: Text(
                    '#${frame.seq} ${frame.event.toUpperCase()}',
                    style: TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      color: badgeColor,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              frame.data.toString(),
              style: const TextStyle(fontSize: 12),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildMetricDictionaryPane(WorkbenchController ctrl) {
    return ListView.builder(
      padding: const EdgeInsets.all(16),
      itemCount: ctrl.metrics.length,
      itemBuilder: (context, idx) {
        final m = ctrl.metrics[idx];
        return Card(
          child: ListTile(
            title: Text('${m.displayName} (${m.metricId})'),
            subtitle: Text('${m.formulaExpr}  [${m.unit}]\n${m.description}'),
            isThreeLine: true,
          ),
        );
      },
    );
  }

  Widget _kpiTile(String label, String value) {
    return SizedBox(
      width: 190,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(label, style: const TextStyle(fontSize: 11, color: Colors.grey)),
              const SizedBox(height: 6),
              Text(
                value,
                style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
