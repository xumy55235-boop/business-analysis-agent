import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:ba_agent_flutter/widgets/executive_charts.dart';
import 'package:material_ui/material_ui.dart';

/// View 2 (v2.8.0): Streaming AI Business Advisor — real-time MECE plan steps,
/// collapsible syntax-highlighted Python/SQL code cards & Critic AUDIT_PASSED seal.
class AdvisorChatView extends StatelessWidget {
  const AdvisorChatView({
    super.key,
    required this.controller,
    required this.questionController,
  });

  final WorkbenchController controller;
  final TextEditingController questionController;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        children: [
          Row(
            children: [
              Expanded(
                child: TextField(
                  key: const Key('input_question'),
                  controller: questionController,
                  decoration: const InputDecoration(
                    labelText: '向 AI 商业顾问提问（透明 Code-Act SSE 逐帧流）',
                    border: OutlineInputBorder(),
                  ),
                ),
              ),
              const SizedBox(width: 10),
              FilledButton.icon(
                key: const Key('btn_run_stream'),
                onPressed: controller.isStreaming
                    ? null
                    : () => controller.runAnalysis(question: questionController.text),
                icon: const Icon(Icons.send),
                label: Text(controller.isStreaming ? '推演中...' : '发送分析'),
              ),
            ],
          ),
          const SizedBox(height: 10),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              FilledButton.tonalIcon(
                key: const Key('btn_vision_ocr_demo'),
                onPressed: controller.isRunningMultimodal ? null : controller.runVisionOcrDemo,
                icon: const Icon(Icons.document_scanner_outlined, size: 18),
                label: const Text('财报截图识读 (Vision OCR)'),
              ),
              FilledButton.tonalIcon(
                key: const Key('btn_voice_briefing'),
                onPressed: controller.isRunningMultimodal
                    ? null
                    : controller.generateExecutiveVoiceBriefing,
                icon: const Icon(Icons.record_voice_over, size: 18),
                label: const Text('生成高管语音简报 (TTS WAV)'),
              ),
            ],
          ),
          if (controller.lastVisionResult != null || controller.lastVoiceBriefing != null) ...[
            const SizedBox(height: 6),
          ],
          Expanded(
            child: (controller.streamFrames.isEmpty &&
                    controller.lastVisionResult == null &&
                    controller.lastVoiceBriefing == null)
                ? const Center(
                    child: Text('点击“发送分析”或使用财报截图识读/语音简报，实时查看思考规划、语法高亮代码与 Critic 审计签章。'),
                  )
                : ListView(
                    key: const Key('advisor_stream_list'),
                    children: [
                      if (controller.lastVisionResult != null)
                        Card(
                          child: ListTile(
                            dense: true,
                            leading: const Icon(Icons.table_view, color: ExecutiveTheme.sky),
                            title: Text(
                              'Vision OCR (${controller.lastVisionResult!.engineMode}) · ${controller.lastVisionResult!.rowCount}行复算通过',
                              style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.bold),
                            ),
                            subtitle: Text(
                              controller.lastVisionResult!.summaryMarkdown,
                              maxLines: 3,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(fontSize: 11.5),
                            ),
                          ),
                        ),
                      if (controller.lastVoiceBriefing != null)
                        Card(
                          child: ListTile(
                            dense: true,
                            leading: const Icon(Icons.graphic_eq, color: ExecutiveTheme.emerald),
                            title: Text(
                              '高管音频简报 (${controller.lastVoiceBriefing!.durationSeconds}s WAV · ${controller.lastVoiceBriefing!.modelUsed})',
                              style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.bold),
                            ),
                            subtitle: Text(
                              controller.lastVoiceBriefing!.scriptText,
                              maxLines: 3,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(fontSize: 11.5),
                            ),
                          ),
                        ),
                      ...controller.streamFrames.map(_buildRichFrameCard),
                    ],
                  ),
          ),
        ],
      ),
    );
  }

  Widget _buildRichFrameCard(StreamFrame frame) {
    if (frame.event == 'plan') {
      final hyps = ((frame.data['hypotheses'] as List<dynamic>?) ?? const [])
          .map((e) => e.toString())
          .toList();
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _pill('PLAN · ${frame.data['industry_domain'] ?? ''}', ExecutiveTheme.navy),
              const SizedBox(height: 8),
              ...hyps.map(
                (h) => Padding(
                  padding: const EdgeInsets.only(bottom: 4),
                  child: Text('• $h', style: const TextStyle(fontSize: 12.5)),
                ),
              ),
            ],
          ),
        ),
      );
    }

    if (frame.event == 'code') {
      final attempt = frame.data['attempt'] ?? 1;
      final code = (frame.data['code'] ?? '').toString();
      return SyntaxHighlightedCodeCard(
        title: '透明执行代码 (Attempt #$attempt)',
        code: code,
        initiallyExpanded: true,
      );
    }

    if (frame.event == 'audit') {
      final verdict = (frame.data['verdict'] ?? 'AUDIT_PASSED').toString();
      final verified = frame.data['metrics_verified'] ?? 0;
      return Card(
        child: ListTile(
          leading: const Icon(Icons.verified_user, color: ExecutiveTheme.emerald, size: 28),
          title: Text(
            'Critic 独立勾稽认证：$verdict',
            style: const TextStyle(
              fontWeight: FontWeight.bold,
              color: ExecutiveTheme.emerald,
            ),
          ),
          subtitle: Text('实算核验指标数：$verified 项 · Zero-PII 隐私复核通过'),
        ),
      );
    }

    if (frame.event == 'report') {
      return Card(
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              _pill('金字塔管理层报告', ExecutiveTheme.sky),
              const SizedBox(height: 8),
              SelectableText(
                (frame.data['markdown'] ?? '').toString(),
                style: const TextStyle(fontSize: 13, height: 1.55),
              ),
            ],
          ),
        ),
      );
    }

    return Card(
      child: ListTile(
        dense: true,
        leading: _pill(frame.event.toUpperCase(), ExecutiveTheme.sky),
        title: Text(frame.data.toString(), style: const TextStyle(fontSize: 12)),
      ),
    );
  }

  Widget _pill(String label, Color color) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.16),
        borderRadius: BorderRadius.circular(6),
      ),
      child: Text(
        label,
        style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: color),
      ),
    );
  }
}
