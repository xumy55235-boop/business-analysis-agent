import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:ba_agent_flutter/views/advisor_chat_view.dart';
import 'package:ba_agent_flutter/views/cockpit_view.dart';
import 'package:ba_agent_flutter/views/pii_import_wizard_view.dart';
import 'package:ba_agent_flutter/views/sync_delivery_center_view.dart';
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
          title: 'BA-Agent Studio (形态 B · v3.0.0)',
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
        CockpitView(
          controller: ctrl,
          onConfigureServer: _showServerConnectDialog,
          onLaunchDemo: (demo) {
            _questionController.text = demo.defaultQuestion;
            setState(() => _selectedNavIndex = 1);
            ctrl.runAnalysis(question: demo.defaultQuestion, demoId: demo.demoId);
          },
        ),
        AdvisorChatView(
          controller: ctrl,
          questionController: _questionController,
        ),
        PiiImportWizardView(controller: ctrl),
        SyncDeliveryCenterView(controller: ctrl),
        _buildMetricDictionaryPane(ctrl),
      ],
    );

    return Scaffold(
      appBar: AppBar(
        title: Row(
          children: [
            const Flexible(
              child: Text(
                'BA-Agent Studio · 形态 B (v3.0.0)',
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
                  icon: Icon(Icons.smart_toy_outlined),
                  selectedIcon: Icon(Icons.smart_toy),
                  label: Text('AI 顾问'),
                ),
                NavigationRailDestination(
                  icon: Icon(Icons.shield_outlined),
                  selectedIcon: Icon(Icons.shield),
                  label: Text('隐私导入'),
                ),
                NavigationRailDestination(
                  icon: Icon(Icons.sync_alt_outlined),
                  selectedIcon: Icon(Icons.sync_alt),
                  label: Text('互通交付'),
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
                NavigationDestination(icon: Icon(Icons.smart_toy), label: 'AI 顾问'),
                NavigationDestination(icon: Icon(Icons.shield), label: '隐私导入'),
                NavigationDestination(icon: Icon(Icons.sync_alt), label: '互通交付'),
                NavigationDestination(icon: Icon(Icons.menu_book), label: '指标词典'),
              ],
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
}
