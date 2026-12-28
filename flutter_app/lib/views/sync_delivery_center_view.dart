import 'dart:io';

import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:material_ui/material_ui.dart';

/// View 4 (v3.0.0 — Gen-3 Milestone):
/// Cross-Device Morphology A <-> B Session Sync, Shared SQLite Executive Pinboard,
/// and 4-Format Deliverable (HTML / PDF / PPTX / Excel) Export + SHA-256 Download Center.
class SyncDeliveryCenterView extends StatefulWidget {
  const SyncDeliveryCenterView({
    super.key,
    required this.controller,
  });

  final WorkbenchController controller;

  @override
  State<SyncDeliveryCenterView> createState() => _SyncDeliveryCenterViewState();
}

class _SyncDeliveryCenterViewState extends State<SyncDeliveryCenterView> {
  final TextEditingController _newSessionCtrl = TextEditingController();

  @override
  void dispose() {
    _newSessionCtrl.dispose();
    super.dispose();
  }

  Future<void> _openLocalFile(String path) async {
    if (Platform.isWindows) {
      await Process.start('cmd', ['/c', 'start', '', path], runInShell: true);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('已调用系统默认程序打开：$path')),
        );
      }
    } else {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('文件已保存至本机目录，可通过文件管理器分享：$path')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final ctrl = widget.controller;
    final snap = ctrl.activeSessionSync;
    final isLive = ctrl.connectionMode == ConnectionMode.live;

    return ListView(
      key: const Key('sync_delivery_list'),
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Icon(
                      isLive ? Icons.sync : Icons.sync_disabled,
                      color: isLive ? ExecutiveTheme.emerald : ExecutiveTheme.amber,
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        isLive
                            ? '形态 A ↔ 形态 B 跨端 SQLite 实时互通已就绪'
                            : '跨端互通中心 · 离线演示视图',
                        style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
                      ),
                    ),
                    FilledButton.tonalIcon(
                      key: const Key('btn_refresh_sync'),
                      onPressed: ctrl.isSyncing ? null : ctrl.refreshActiveSessionSync,
                      icon: const Icon(Icons.refresh, size: 18),
                      label: Text(ctrl.isSyncing ? '同步中...' : '刷新同步'),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                Text(
                  '局域网接入参考地址：${ctrl.lanAddresses.map((ip) => 'http://$ip:8000').join('  |  ')}',
                  style: const TextStyle(fontSize: 12, color: Colors.grey),
                ),
                if (snap != null) ...[
                  const SizedBox(height: 6),
                  Text(
                    '当前会话状态指纹：${snap.syncFingerprint.length > 16 ? snap.syncFingerprint.substring(0, 16) : snap.syncFingerprint} · 业务表 ${snap.tableCount} 张 · 对话 ${snap.messages.length} 条',
                    style: const TextStyle(fontSize: 12, color: ExecutiveTheme.sky),
                  ),
                ],
                const SizedBox(height: 10),
                Row(
                  children: [
                    Expanded(
                      child: TextField(
                        key: const Key('input_new_session_title'),
                        controller: _newSessionCtrl,
                        decoration: const InputDecoration(
                          isDense: true,
                          labelText: '新建跨端共享分析会话标题',
                          border: OutlineInputBorder(),
                        ),
                      ),
                    ),
                    const SizedBox(width: 8),
                    FilledButton.icon(
                      key: const Key('btn_create_session'),
                      onPressed: () async {
                        final txt = _newSessionCtrl.text;
                        _newSessionCtrl.clear();
                        await ctrl.createNewSession(txt);
                      },
                      icon: const Icon(Icons.add),
                      label: const Text('新建会话'),
                    ),
                  ],
                ),
                const SizedBox(height: 10),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: ctrl.sessions.map((s) {
                    final selected = s.sessionId == ctrl.activeSessionId;
                    return ChoiceChip(
                      key: Key('session_chip_${s.sessionId}'),
                      label: Text('${s.title} (${s.pinnedChartCount}图)'),
                      selected: selected,
                      onSelected: (_) => ctrl.switchSession(s.sessionId),
                    );
                  }).toList(),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 14),
        Row(
          children: [
            const Expanded(
              child: Text(
                '双端同步高管看板 (Executive Pinboard)',
                style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
              ),
            ),
            TextButton.icon(
              key: const Key('btn_pin_sample_chart'),
              onPressed: () {
                ctrl.pinChartToBoard(
                  PinnedChartRecord(
                    chartId: 'mob_pin_${DateTime.now().millisecondsSinceEpoch}',
                    chartType: 'waterfall_attribution',
                    title: '移动端钉选 · 全渠道净利桥瀑布图',
                    figureJson: '{"data":[],"layout":{"title":"Mobile Pinned Profit Bridge"}}',
                    insights: const ['来自形态 B Flutter 端同步钉选，形态 A 桌面端实时可见'],
                  ),
                );
              },
              icon: const Icon(Icons.push_pin, size: 18),
              label: const Text('钉选示例图'),
            ),
          ],
        ),
        const SizedBox(height: 6),
        if (ctrl.pinnedCharts.isEmpty)
          const Card(
            child: ListTile(
              leading: Icon(Icons.push_pin_outlined),
              title: Text('当前会话暂无钉选图表'),
              subtitle: Text('在形态 A 桌面端或此处点击“钉选示例图”，图表将通过 SQLite 实时双向同步。'),
            ),
          )
        else
          ...ctrl.pinnedCharts.map(
            (ch) => Card(
              child: ListTile(
                leading: const Icon(Icons.insert_chart, color: ExecutiveTheme.sky),
                title: Text(ch.title, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text(
                  '[${ch.chartType}] ${ch.insights.isNotEmpty ? ch.insights.first : '跨端已同步'}',
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
                trailing: IconButton(
                  key: Key('btn_unpin_${ch.chartId}'),
                  tooltip: '取消钉选',
                  icon: const Icon(Icons.delete_outline, color: ExecutiveTheme.coral),
                  onPressed: () => ctrl.unpinChartFromBoard(ch.chartId),
                ),
              ),
            ),
          ),
        const SizedBox(height: 14),
        Row(
          children: [
            const Expanded(
              child: Text(
                '四格式商业汇报交付中心 (HTML / PDF / PPTX / Excel)',
                style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
              ),
            ),
            FilledButton.icon(
              key: const Key('btn_trigger_4format_export'),
              onPressed: ctrl.isExporting
                  ? null
                  : () => ctrl.triggerFourFormatExport(includePdf: true),
              icon: const Icon(Icons.auto_awesome_motion, size: 18),
              label: Text(ctrl.isExporting ? '生成中...' : '一键生成四格式'),
            ),
          ],
        ),
        const SizedBox(height: 8),
        ...ctrl.sessionExports.map((exp) {
          final downloaded = ctrl.downloadedExports[exp.exportId];
          final kb = (exp.sizeBytes / 1024).toStringAsFixed(1);
          return Card(
            child: ListTile(
              leading: _formatBadge(exp.formatName),
              title: Text(exp.filename, style: const TextStyle(fontSize: 13)),
              subtitle: Text(
                downloaded != null
                    ? '已下载验真 (${downloaded.checksumVerified ? 'SHA-256 OK' : 'MISMATCH'}) · ${downloaded.savedPath}'
                    : '$kb KB · SHA-256 ${exp.sha256.length > 12 ? exp.sha256.substring(0, 12) : exp.sha256}...',
                style: const TextStyle(fontSize: 11.5),
              ),
              trailing: Wrap(
                spacing: 4,
                children: [
                  IconButton(
                    key: Key('btn_dl_${exp.exportId}'),
                    tooltip: '下载并验真 SHA-256',
                    icon: const Icon(Icons.download_for_offline, color: ExecutiveTheme.emerald),
                    onPressed: () => ctrl.downloadAndVerifyExport(exp),
                  ),
                  if (downloaded != null)
                    IconButton(
                      tooltip: '系统打开 / 分享',
                      icon: const Icon(Icons.open_in_new, color: ExecutiveTheme.sky),
                      onPressed: () => _openLocalFile(downloaded.savedPath),
                    ),
                ],
              ),
            ),
          );
        }),
      ],
    );
  }

  Widget _formatBadge(String fmt) {
    final upper = fmt.toUpperCase();
    final Color color;
    switch (fmt.toLowerCase()) {
      case 'html':
        color = ExecutiveTheme.sky;
      case 'pdf':
        color = ExecutiveTheme.coral;
      case 'pptx':
        color = ExecutiveTheme.amber;
      case 'excel':
        color = ExecutiveTheme.emerald;
      default:
        color = ExecutiveTheme.navy;
    }
    return Container(
      width: 52,
      padding: const EdgeInsets.symmetric(vertical: 6),
      alignment: Alignment.center,
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.16),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color),
      ),
      child: Text(
        upper,
        style: TextStyle(fontSize: 10.5, fontWeight: FontWeight.bold, color: color),
      ),
    );
  }
}
