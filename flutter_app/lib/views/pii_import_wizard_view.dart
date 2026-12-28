import 'package:ba_agent_flutter/services/api_stream_client.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:ba_agent_flutter/utils/local_pii_redactor.dart';
import 'package:material_ui/material_ui.dart';

/// View 3 (v2.8.0): Mobile Data Import & Local One-Click SHA-256 Privacy Redaction Wizard.
class PiiImportWizardView extends StatefulWidget {
  const PiiImportWizardView({super.key, required this.controller});

  final WorkbenchController controller;

  @override
  State<PiiImportWizardView> createState() => _PiiImportWizardViewState();
}

class _PiiImportWizardViewState extends State<PiiImportWizardView> {
  static const String _sampleDirtyCsv = '''
order_id,phone,email,region,net_amount
ORD_1001,13800138000,alice@example.com,East,48.5
ORD_1002,13912345678,bob@example.com,South,62.0
ORD_1003,13688889999,carol@example.com,North,39.0
''';

  final TextEditingController _csvCtrl = TextEditingController(text: _sampleDirtyCsv.trim());
  LocalPiiScanReport? _scanReport;
  LocalRedactionOutput? _redactedOutput;
  String? _uploadMessage;
  bool _uploading = false;

  @override
  void dispose() {
    _csvCtrl.dispose();
    super.dispose();
  }

  void _runLocalScan() {
    setState(() {
      _scanReport = LocalPiiRedactor.scanCsv(_csvCtrl.text);
      _redactedOutput = null;
      _uploadMessage = null;
    });
  }

  void _applyLocalSha256() {
    final res = LocalPiiRedactor.redactCsv(_csvCtrl.text);
    setState(() {
      _redactedOutput = res;
      _scanReport = LocalPiiRedactor.scanCsv(res.redactedCsv);
      _uploadMessage = null;
    });
  }

  Future<void> _uploadRedactedToBackend() async {
    final redacted = _redactedOutput;
    if (redacted == null || !redacted.postScanPassed) return;
    final ctrl = widget.controller;
    if (ctrl.connectionMode != ConnectionMode.live ||
        ctrl.serverUrl == null ||
        ctrl.activeSessionId == null) {
      setState(() {
        _uploadMessage = '离线模式校验完成：已就绪可随时上传至 FastAPI 会话（Zero-PII PASSED）。';
      });
      return;
    }

    setState(() => _uploading = true);
    try {
      final client = BaAgentApiClient(baseUrl: ctrl.serverUrl!);
      final resp = await client.uploadCsvText(
        sessionId: ctrl.activeSessionId!,
        filename: 'mobile_redacted_orders.csv',
        csvText: redacted.redactedCsv,
      );
      setState(() {
        _uploadMessage = '上传成功：表 `${resp['table']?['table_name'] ?? 'mobile_redacted_orders'}` 已安全入库！';
      });
    } catch (e) {
      setState(() => _uploadMessage = '上传失败：$e');
    } finally {
      setState(() => _uploading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final scan = _scanReport;
    final redacted = _redactedOutput;

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        const Text(
          '移动端数据导入与本地 SHA-256 隐私脱敏向导',
          style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 6),
        const Text(
          '严禁未脱敏隐私出端：所有手机号、身份证号、邮箱均在设备本地不可逆加盐 SHA-256 哈希化后再进入分析沙箱。',
          style: TextStyle(fontSize: 12, color: Colors.grey),
        ),
        const SizedBox(height: 12),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text('步骤 1：粘贴或加载待导入 CSV 业务表', style: TextStyle(fontWeight: FontWeight.bold)),
                const SizedBox(height: 8),
                TextField(
                  key: const Key('input_csv_wizard'),
                  controller: _csvCtrl,
                  maxLines: 5,
                  style: const TextStyle(fontFamily: 'monospace', fontSize: 12),
                  decoration: const InputDecoration(border: OutlineInputBorder()),
                ),
                const SizedBox(height: 10),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    FilledButton.icon(
                      key: const Key('btn_local_pii_scan'),
                      onPressed: _runLocalScan,
                      icon: const Icon(Icons.shield_outlined),
                      label: const Text('步骤 2：本地隐私扫描'),
                    ),
                    FilledButton.tonalIcon(
                      key: const Key('btn_local_sha256_redact'),
                      onPressed: _applyLocalSha256,
                      icon: const Icon(Icons.lock),
                      label: const Text('步骤 3：一键本地 SHA-256 脱敏'),
                    ),
                  ],
                ),
              ],
            ),
          ),
        ),
        if (scan != null) ...[
          const SizedBox(height: 10),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Icon(
                        scan.hasPii ? Icons.gpp_bad : Icons.verified_user,
                        color: scan.hasPii ? ExecutiveTheme.coral : ExecutiveTheme.emerald,
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: Text(
                          scan.hasPii
                              ? '拦截预警：发现 ${scan.findings.length} 处未脱敏隐私列（共 ${scan.rowCount} 行）'
                              : 'Zero-PII 门控复核通过：零明文敏感信息！',
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: scan.hasPii ? ExecutiveTheme.coral : ExecutiveTheme.emerald,
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  ...scan.findings.map(
                    (f) => Padding(
                      padding: const EdgeInsets.only(bottom: 6),
                      child: Text(
                        '• 列 `${f.column}` [${f.category}, ${f.affectedRows}行]：打码样本 ${f.sampleMasked} → SHA-256 ${f.sampleHashed.substring(0, 16)}...',
                        style: const TextStyle(fontSize: 12),
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
        if (redacted != null) ...[
          const SizedBox(height: 10),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    '脱敏完成：已哈希列 ${redacted.columnsHashed.join(", ")}（${redacted.valuesHashed} 个敏感值）',
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      color: ExecutiveTheme.emerald,
                    ),
                  ),
                  const SizedBox(height: 8),
                  Container(
                    width: double.infinity,
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: const Color(0xFF0F172A),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: SelectableText(
                      redacted.redactedCsv,
                      style: const TextStyle(
                        fontFamily: 'monospace',
                        fontSize: 11,
                        color: Color(0xFF34D399),
                      ),
                    ),
                  ),
                  const SizedBox(height: 10),
                  FilledButton.icon(
                    key: const Key('btn_upload_redacted_csv'),
                    onPressed: _uploading ? null : _uploadRedactedToBackend,
                    icon: const Icon(Icons.cloud_upload),
                    label: Text(_uploading ? '上传中...' : '上传已脱敏数据至当前会话'),
                  ),
                  if (_uploadMessage != null) ...[
                    const SizedBox(height: 8),
                    Text(_uploadMessage!, style: const TextStyle(fontSize: 12)),
                  ],
                ],
              ),
            ),
          ),
        ],
      ],
    );
  }
}
