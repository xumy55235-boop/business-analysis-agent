// Typed Dart 3 protocol models mirroring the shared FastAPI SSE/REST backend.

class ServerHealthInfo {
  const ServerHealthInfo({
    required this.status,
    required this.version,
    required this.zeroPiiRedline,
    required this.supportedChartTypes,
    required this.semanticMetricCount,
    required this.demoCount,
    required this.plannerModel,
    required this.coderModel,
    required this.fastModel,
  });

  final String status;
  final String version;
  final bool zeroPiiRedline;
  final List<String> supportedChartTypes;
  final int semanticMetricCount;
  final int demoCount;
  final String plannerModel;
  final String coderModel;
  final String fastModel;

  factory ServerHealthInfo.fromJson(Map<String, dynamic> json) {
    final models = (json['gemini_models'] as Map<String, dynamic>?) ?? const {};
    return ServerHealthInfo(
      status: (json['status'] ?? 'unknown').toString(),
      version: (json['version'] ?? '3.4.0').toString(),
      zeroPiiRedline: json['zero_pii_redline'] == true,
      supportedChartTypes: ((json['supported_chart_types'] as List<dynamic>?) ??
              const [])
          .map((e) => e.toString())
          .toList(),
      semanticMetricCount: (json['semantic_metric_count'] as num?)?.toInt() ?? 0,
      demoCount: (json['demo_count'] as num?)?.toInt() ?? 0,
      plannerModel: (models['planner'] ?? 'gemini-4-carbon').toString(),
      coderModel: (models['coder'] ?? 'gemini-4-argon').toString(),
      fastModel: (models['fast'] ?? 'gemini-4-hydrogen').toString(),
    );
  }
}

class DemoCapsule {
  const DemoCapsule({
    required this.demoId,
    required this.title,
    required this.industryDomain,
    required this.defaultQuestion,
  });

  final String demoId;
  final String title;
  final String industryDomain;
  final String defaultQuestion;

  factory DemoCapsule.fromJson(Map<String, dynamic> json) {
    return DemoCapsule(
      demoId: (json['demo_id'] ?? '').toString(),
      title: (json['title'] ?? '').toString(),
      industryDomain: (json['industry_domain'] ?? '').toString(),
      defaultQuestion: (json['default_question'] ?? '').toString(),
    );
  }
}

class SemanticMetricItem {
  const SemanticMetricItem({
    required this.metricId,
    required this.displayName,
    required this.industryDomain,
    required this.formulaExpr,
    required this.unit,
    required this.description,
  });

  final String metricId;
  final String displayName;
  final String industryDomain;
  final String formulaExpr;
  final String unit;
  final String description;

  factory SemanticMetricItem.fromJson(Map<String, dynamic> json) {
    return SemanticMetricItem(
      metricId: (json['metric_id'] ?? '').toString(),
      displayName: (json['display_name'] ?? '').toString(),
      industryDomain: (json['industry_domain'] ?? '').toString(),
      formulaExpr: (json['formula_expr'] ?? '').toString(),
      unit: (json['unit'] ?? '').toString(),
      description: (json['description'] ?? '').toString(),
    );
  }
}

class SessionSummary {
  const SessionSummary({
    required this.sessionId,
    required this.title,
    required this.industryDomain,
    required this.updatedAt,
    required this.pinnedChartCount,
  });

  final String sessionId;
  final String title;
  final String industryDomain;
  final String updatedAt;
  final int pinnedChartCount;

  factory SessionSummary.fromJson(Map<String, dynamic> json) {
    final pinned = (json['pinned_charts'] as List<dynamic>?) ?? const [];
    return SessionSummary(
      sessionId: (json['session_id'] ?? '').toString(),
      title: (json['title'] ?? '').toString(),
      industryDomain: (json['industry_domain'] ?? 'cross_industry').toString(),
      updatedAt: (json['updated_at'] ?? '').toString(),
      pinnedChartCount: pinned.length,
    );
  }
}

class PinnedChartRecord {
  const PinnedChartRecord({
    required this.chartId,
    required this.chartType,
    required this.title,
    required this.figureJson,
    this.insights = const [],
  });

  final String chartId;
  final String chartType;
  final String title;
  final String figureJson;
  final List<String> insights;

  factory PinnedChartRecord.fromJson(Map<String, dynamic> json) {
    return PinnedChartRecord(
      chartId: (json['chart_id'] ?? '').toString(),
      chartType: (json['chart_type'] ?? 'custom').toString(),
      title: (json['title'] ?? '').toString(),
      figureJson: (json['figure_json'] ?? '{}').toString(),
      insights: ((json['insights'] as List<dynamic>?) ?? const [])
          .map((e) => e.toString())
          .toList(),
    );
  }

  Map<String, dynamic> toJson() => {
        'chart_id': chartId,
        'chart_type': chartType,
        'title': title,
        'figure_json': figureJson,
        'insights': insights,
      };
}

class ExportArtifactRecord {
  const ExportArtifactRecord({
    required this.exportId,
    required this.formatName,
    required this.filename,
    required this.sizeBytes,
    required this.sha256,
    required this.downloadUrl,
    required this.createdAt,
  });

  final String exportId;
  final String formatName;
  final String filename;
  final int sizeBytes;
  final String sha256;
  final String downloadUrl;
  final String createdAt;

  factory ExportArtifactRecord.fromJson(Map<String, dynamic> json) {
    final eid = (json['export_id'] ?? '').toString();
    return ExportArtifactRecord(
      exportId: eid,
      formatName: (json['format_name'] ?? 'unknown').toString(),
      filename: (json['filename'] ?? 'report').toString(),
      sizeBytes: (json['size_bytes'] as num?)?.toInt() ?? 0,
      sha256: (json['sha256'] ?? '').toString(),
      downloadUrl:
          (json['download_url'] ?? '/api/v1/exports/$eid/download').toString(),
      createdAt: (json['created_at'] ?? '').toString(),
    );
  }
}

class SessionMessageRecord {
  const SessionMessageRecord({
    required this.messageId,
    required this.role,
    required this.content,
    required this.auditVerdict,
    required this.createdAt,
  });

  final String messageId;
  final String role;
  final String content;
  final String auditVerdict;
  final String createdAt;

  factory SessionMessageRecord.fromJson(Map<String, dynamic> json) {
    return SessionMessageRecord(
      messageId: (json['message_id'] ?? '').toString(),
      role: (json['role'] ?? 'assistant').toString(),
      content: (json['content'] ?? '').toString(),
      auditVerdict: (json['audit_verdict'] ?? '').toString(),
      createdAt: (json['created_at'] ?? '').toString(),
    );
  }
}

class SessionSyncSnapshot {
  const SessionSyncSnapshot({
    required this.sessionId,
    required this.title,
    required this.industryDomain,
    required this.updatedAt,
    required this.syncFingerprint,
    required this.tableCount,
    required this.messages,
    required this.pinnedCharts,
    required this.exports,
  });

  final String sessionId;
  final String title;
  final String industryDomain;
  final String updatedAt;
  final String syncFingerprint;
  final int tableCount;
  final List<SessionMessageRecord> messages;
  final List<PinnedChartRecord> pinnedCharts;
  final List<ExportArtifactRecord> exports;

  factory SessionSyncSnapshot.fromJson(Map<String, dynamic> json) {
    final counts = (json['counts'] as Map<String, dynamic>?) ?? const {};
    final tables = (json['tables'] as List<dynamic>?) ?? const [];
    final rawMsgs = (json['messages'] as List<dynamic>?) ?? const [];
    final rawPinned = (json['pinned_charts'] as List<dynamic>?) ?? const [];
    final rawExports = (json['exports'] as List<dynamic>?) ?? const [];
    return SessionSyncSnapshot(
      sessionId: (json['session_id'] ?? '').toString(),
      title: (json['title'] ?? '').toString(),
      industryDomain: (json['industry_domain'] ?? 'cross_industry').toString(),
      updatedAt: (json['updated_at'] ?? '').toString(),
      syncFingerprint: (json['sync_fingerprint'] ?? '').toString(),
      tableCount: (counts['tables'] as num?)?.toInt() ?? tables.length,
      messages: rawMsgs
          .map((e) => SessionMessageRecord.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
      pinnedCharts: rawPinned
          .map((e) => PinnedChartRecord.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
      exports: rawExports
          .map((e) => ExportArtifactRecord.fromJson(Map<String, dynamic>.from(e as Map)))
          .toList(),
    );
  }
}

class ExportDownloadResult {
  const ExportDownloadResult({
    required this.exportId,
    required this.formatName,
    required this.savedPath,
    required this.byteLength,
    required this.computedSha256,
    required this.serverSha256,
    required this.checksumVerified,
  });

  final String exportId;
  final String formatName;
  final String savedPath;
  final int byteLength;
  final String computedSha256;
  final String serverSha256;
  final bool checksumVerified;
}

class VisionExtractSummary {
  const VisionExtractSummary({
    required this.datasetId,
    required this.engineMode,
    required this.modelUsed,
    required this.rowCount,
    required this.verifiedMetrics,
    required this.summaryMarkdown,
    required this.zeroPiiPassed,
  });

  final String datasetId;
  final String engineMode;
  final String modelUsed;
  final int rowCount;
  final Map<String, dynamic> verifiedMetrics;
  final String summaryMarkdown;
  final bool zeroPiiPassed;

  factory VisionExtractSummary.fromJson(Map<String, dynamic> json) {
    final rows = (json['rows'] as List<dynamic>?) ?? const [];
    return VisionExtractSummary(
      datasetId: (json['dataset_id'] ?? 'vision_table').toString(),
      engineMode: (json['engine_mode'] ?? 'offline_png_structured_ocr').toString(),
      modelUsed: (json['model_used'] ?? 'gemini-4-carbon').toString(),
      rowCount: rows.length,
      verifiedMetrics: Map<String, dynamic>.from(
        (json['sandbox_verified_metrics'] as Map<dynamic, dynamic>?) ?? const {},
      ),
      summaryMarkdown: (json['summary_markdown'] ?? '').toString(),
      zeroPiiPassed: json['zero_pii_passed'] == true,
    );
  }
}

class VoiceBriefingSummary {
  const VoiceBriefingSummary({
    required this.exportId,
    required this.filename,
    required this.downloadUrl,
    required this.durationSeconds,
    required this.sizeBytes,
    required this.sha256,
    required this.engineMode,
    required this.modelUsed,
    required this.scriptText,
    required this.zeroPiiPassed,
  });

  final String exportId;
  final String filename;
  final String downloadUrl;
  final double durationSeconds;
  final int sizeBytes;
  final String sha256;
  final String engineMode;
  final String modelUsed;
  final String scriptText;
  final bool zeroPiiPassed;

  factory VoiceBriefingSummary.fromJson(Map<String, dynamic> json) {
    return VoiceBriefingSummary(
      exportId: (json['export_id'] ?? '').toString(),
      filename: (json['filename'] ?? 'executive_briefing.wav').toString(),
      downloadUrl: (json['download_url'] ?? '').toString(),
      durationSeconds: (json['duration_seconds'] as num?)?.toDouble() ?? 0.0,
      sizeBytes: (json['size_bytes'] as num?)?.toInt() ?? 0,
      sha256: (json['sha256'] ?? '').toString(),
      engineMode: (json['engine_mode'] ?? 'offline_studio_wav_fallback').toString(),
      modelUsed: (json['model_used'] ?? 'gemini-3.8-flash-tts').toString(),
      scriptText: (json['script_text'] ?? '').toString(),
      zeroPiiPassed: json['zero_pii_passed'] == true,
    );
  }
}

class StreamFrame {
  const StreamFrame({
    required this.event,
    required this.seq,
    required this.timestamp,
    required this.data,
  });

  final String event;
  final int seq;
  final String timestamp;
  final Map<String, dynamic> data;

  factory StreamFrame.fromJson(Map<String, dynamic> json) {
    return StreamFrame(
      event: (json['event'] ?? 'unknown').toString(),
      seq: (json['seq'] as num?)?.toInt() ?? 0,
      timestamp: (json['timestamp'] ?? '').toString(),
      data: Map<String, dynamic>.from(
        (json['data'] as Map<dynamic, dynamic>?) ?? const {},
      ),
    );
  }
}

/// Built-in Zero-PII offline demo payloads used when no FastAPI server is reachable.
class OfflineDemoFixtures {
  static const ServerHealthInfo health = ServerHealthInfo(
    status: 'offline_demo',
    version: '3.4.0',
    zeroPiiRedline: true,
    supportedChartTypes: [
      'waterfall_attribution',
      'conversion_funnel',
      'cohort_heatmap',
      'rfm_quadrant',
      'dupont_treemap',
      'forecast_band',
      'monte_carlo_hist',
      'shap_bar',
      'sensitivity_tornado',
      'store_scatter',
    ],
    semanticMetricCount: 15,
    demoCount: 5,
    plannerModel: 'gemini-4-carbon',
    coderModel: 'gemini-4-argon',
    fastModel: 'gemini-4-hydrogen',
  );

  static const List<DemoCapsule> demos = [
    DemoCapsule(
      demoId: 'store_anomaly_radar',
      title: '连锁门店异常巡检雷达与竞争散点图 (180店)',
      industryDomain: 'visual_anomaly_radar',
      defaultQuestion: '使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图',
    ),
    DemoCapsule(
      demoId: 'what_if_pnl',
      title: '全渠道经营损益与 What-If 反事实推演 (10渠道×12月)',
      industryDomain: 'what_if_semantic_simulation',
      defaultQuestion: '如果砍掉末位 20% 低效渠道并将客单价上调 4%，假设价格弹性为 -0.5，净利增加多少？',
    ),
    DemoCapsule(
      demoId: 'customer_lifecycle',
      title: '会员 Cohort 留存、LTV 与 RFM 分群诊断',
      industryDomain: 'customer_lifecycle_growth',
      defaultQuestion: '对6个月会员流水做Cohort留存、12个月LTV预测与RFM分群诊断',
    ),
    DemoCapsule(
      demoId: 'forecasting_shap',
      title: '时间序列杯量预测与 LightGBM + TreeSHAP 归因',
      industryDomain: 'forecasting_ml_shap',
      defaultQuestion: '基于历史日杯量做未来14天SARIMAX杯量预测与LightGBM+SHAP归因',
    ),
    DemoCapsule(
      demoId: 'market_rag',
      title: '行业竞品公开财报对标与 Hybrid RAG 研报溯源',
      industryDomain: 'market_intel_rag',
      defaultQuestion: '对比现制咖啡行业竞品公开财报ROE与门店盈利水平，测算TAM/SAM/SOM空间',
    ),
  ];

  static const List<SemanticMetricItem> metrics = [
    SemanticMetricItem(
      metricId: 'gross_gmv',
      displayName: '毛成交总额 (Gross GMV)',
      industryDomain: 'cross_industry',
      formulaExpr: 'SUM(gross_amount)',
      unit: 'RMB',
      description: '未剔除补贴与退货前的订单吊牌总金额。',
    ),
    SemanticMetricItem(
      metricId: 'net_revenue',
      displayName: '净实收营收 (Net Revenue)',
      industryDomain: 'cross_industry',
      formulaExpr: 'SUM(net_amount)',
      unit: 'RMB',
      description: '剔除优惠券补贴与退货退款后的实收净收入。',
    ),
    SemanticMetricItem(
      metricId: 'net_roas',
      displayName: '净实收 ROAS (Net ROAS)',
      industryDomain: 'ecommerce_omnichannel',
      formulaExpr: 'net_revenue / marketing_spend',
      unit: 'x',
      description: '严格采用净实收除以投流费，杜绝毛GMV虚增。',
    ),
    SemanticMetricItem(
      metricId: 'store_operating_profit',
      displayName: '门店经营利润 (Operating Profit)',
      industryDomain: 'chain_retail_fb',
      formulaExpr: 'net_revenue - total_cogs - marketing_spend - fixed_cost',
      unit: 'RMB',
      description: '扣除直接变动成本、营销费与固定成本后的门店经营利润。',
    ),
    SemanticMetricItem(
      metricId: 'ndr_pct',
      displayName: '净收入留存率 (NDR %)',
      industryDomain: 'saas_subscription',
      formulaExpr: '(starting_arr + expansion - contraction - churn) / starting_arr * 100',
      unit: '%',
      description: 'SaaS 存量客户净留存率核心指标。',
    ),
  ];

  static List<StreamFrame> buildOfflineReplayFrames(String question) {
    final now = DateTime.now().toUtc().toIso8601String();
    return [
      StreamFrame(
        event: 'plan',
        seq: 1,
        timestamp: now,
        data: {
          'industry_domain': 'visual_anomaly_radar',
          'hypotheses': [
            'H1: 联合 3-Sigma 与 Isolation Forest 定位跨指标利润倒挂门店',
            'H2: 评估门店健康度评分并生成四象限竞争力洞察',
          ],
          'version': '3.4.0',
        },
      ),
      StreamFrame(
        event: 'code',
        seq: 2,
        timestamp: now,
        data: {
          'attempt': 1,
          'code': 'radar_rep = run_anomaly_radar(store_kpi_radar)\ncharts = auto_generate_executive_charts(store_kpi_radar)',
          'success': true,
        },
      ),
      StreamFrame(
        event: 'audit',
        seq: 3,
        timestamp: now,
        data: {
          'verdict': 'AUDIT_PASSED',
          'zero_pii_passed': true,
          'metrics_verified': 7,
        },
      ),
      StreamFrame(
        event: 'report',
        seq: 4,
        timestamp: now,
        data: {
          'markdown': '【离线演示报告】问题：$question\n• 扫描 180 家合成零隐私门店，健康度 93.67/100，锁定 6 家双引擎 CRITICAL 异常门店。\n• 连接本地或局域网 FastAPI 服务后可实时运行完整 Python/DuckDB 沙箱与四格式报告导出。',
        },
      ),
      StreamFrame(
        event: 'done',
        seq: 5,
        timestamp: now,
        data: {
          'audit_verdict': 'AUDIT_PASSED',
          'chart_count': 1,
          'elapsed_ms': 18.0,
        },
      ),
    ];
  }

  static const List<PinnedChartRecord> offlinePinnedCharts = [
    PinnedChartRecord(
      chartId: 'offline_waterfall_pnl',
      chartType: 'waterfall_attribution',
      title: 'What-If 全渠道利润桥瀑布图（跨端共享示例）',
      figureJson: '{"data":[],"layout":{"title":"What-If Profit Bridge"}}',
      insights: ['淘汰末位20%渠道 + 涨价4% 预计净利增厚 +¥373,144'],
    ),
    PinnedChartRecord(
      chartId: 'offline_store_radar',
      chartType: 'store_scatter',
      title: '180店双引擎异常雷达竞争散点图',
      figureJson: '{"data":[],"layout":{"title":"Store Radar"}}',
      insights: ['6 家双引擎 CRITICAL 异常门店已自动标红'],
    ),
  ];

  static const List<ExportArtifactRecord> offlineExports = [
    ExportArtifactRecord(
      exportId: 'offline_html',
      formatName: 'html',
      filename: 'ba_agent_executive_dashboard_v3.0.0.html',
      sizeBytes: 4920140,
      sha256: 'offline_demo_preview_html_checksum',
      downloadUrl: '/api/v1/exports/offline_html/download',
      createdAt: 'local',
    ),
    ExportArtifactRecord(
      exportId: 'offline_pdf',
      formatName: 'pdf',
      filename: 'ba_agent_executive_report_v3.0.0.pdf',
      sizeBytes: 318420,
      sha256: 'offline_demo_preview_pdf_checksum',
      downloadUrl: '/api/v1/exports/offline_pdf/download',
      createdAt: 'local',
    ),
    ExportArtifactRecord(
      exportId: 'offline_pptx',
      formatName: 'pptx',
      filename: 'ba_agent_board_deck_v3.0.0.pptx',
      sizeBytes: 94210,
      sha256: 'offline_demo_preview_pptx_checksum',
      downloadUrl: '/api/v1/exports/offline_pptx/download',
      createdAt: 'local',
    ),
    ExportArtifactRecord(
      exportId: 'offline_excel',
      formatName: 'excel',
      filename: 'ba_agent_dynamic_model_v3.0.0.xlsx',
      sizeBytes: 42860,
      sha256: 'offline_demo_preview_excel_checksum',
      downloadUrl: '/api/v1/exports/offline_excel/download',
      createdAt: 'local',
    ),
  ];
}
