import 'package:ba_agent_flutter/models/agent_models.dart';
import 'package:ba_agent_flutter/state/workbench_controller.dart';
import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:ba_agent_flutter/widgets/executive_charts.dart';
import 'package:material_ui/material_ui.dart';

/// View 1 (v2.8.0): Executive Mobile Cockpit — 5-industry KPI tiles,
/// Red/Amber/Green anomaly alert cards, gesture-zoomable native charts & demo launcher.
class CockpitView extends StatefulWidget {
  const CockpitView({
    super.key,
    required this.controller,
    required this.onLaunchDemo,
    required this.onConfigureServer,
  });

  final WorkbenchController controller;
  final void Function(DemoCapsule demo) onLaunchDemo;
  final VoidCallback onConfigureServer;

  @override
  State<CockpitView> createState() => _CockpitViewState();
}

class _CockpitViewState extends State<CockpitView> {
  String _selectedIndustry = '连锁新零售';
  bool _showWaterfall = true;

  static const Map<String, List<(String, String, String)>> _industryKpis = {
    '连锁新零售': [
      ('单店月经营利润', '¥29,780', 'Payback 11.75月'),
      ('门店巡检健康分', '93.67 / 100', '6家 CRITICAL 预警'),
      ('同店增长 SSSG', '+8.4%', '量增+6.1% / 价升+2.2%'),
      ('14天预测总杯量', '7,317 杯', 'SARIMAX MAPE 9.3%'),
    ],
    '全渠道电商': [
      ('净实收 ROAS', '3.82x', '剔除退货与补贴'),
      ('What-If 净利增量', '+¥373,144', '淘汰2尾渠道+降本'),
      ('综合有效补贴率', '16.85%', '较基线收敛 -2.1pp'),
      ('Top20% 营收集中度', '64.78%', '基尼系数 0.624'),
    ],
    'SaaS订阅': [
      ('期末 ARR', '¥1,230万', 'YoY +28.5%'),
      ('净留存率 NDR', '105.0%', '增购覆盖流失'),
      ('Rule of 40', '44.5 分', '健康成长区间'),
      ('LTV / CAC', '4.6x', '回本周期 9.2月'),
    ],
    '制造供应链': [
      ('盈亏平衡产量', '30,000 件', '安全边际率 40%'),
      ('现金转换周期 CCC', '55.43 天', 'DIO+DSO-DPO'),
      ('标准成本差异', '-¥4.2万', '原材料价差可控'),
      ('产能利用率', '84.6%', '峰值弹性充裕'),
    ],
    '战略投研': [
      ('蒙特卡洛 P(NPV>0)', '87.19%', '10,000次模拟'),
      ('P50 中位数 NPV', '¥163.7万', 'WACC=10%'),
      ('竞品最高 ROE', '29.0%', 'PEER_TEA_D 标杆'),
      ('赛道 SOM 空间', '¥345亿', 'TAM 4480亿'),
    ],
  };

  static const List<WaterfallItem> _waterfallData = [
    WaterfallItem(label: '基线净利', value: 1420000, isTotal: true),
    WaterfallItem(label: '裁剪尾渠道', value: 168000),
    WaterfallItem(label: '调价+4%', value: 132000),
    WaterfallItem(label: '弹性回落', value: -34264),
    WaterfallItem(label: '降本增效', value: 107408),
    WaterfallItem(label: '目标净利', value: 1793144, isTotal: true),
  ];

  static const List<ScatterPoint> _scatterData = [
    ScatterPoint(label: 'ST_001', x: 520, y: 42000, isAnomaly: false),
    ScatterPoint(label: 'ST_004', x: 485, y: 36500, isAnomaly: false),
    ScatterPoint(label: 'ST_019', x: 440, y: 28000, isAnomaly: false),
    ScatterPoint(label: 'ST_032', x: 510, y: 39200, isAnomaly: false),
    ScatterPoint(label: 'ST_058', x: 410, y: 19500, isAnomaly: false),
    ScatterPoint(label: 'ST_082', x: 470, y: 31000, isAnomaly: false),
    ScatterPoint(label: 'ST_011', x: 145, y: -28000, isAnomaly: true),
    ScatterPoint(label: 'ST_121', x: 455, y: -46000, isAnomaly: true),
    ScatterPoint(label: 'ST_151', x: 468, y: -44000, isAnomaly: true),
  ];

  @override
  Widget build(BuildContext context) {
    final ctrl = widget.controller;
    final isLive = ctrl.connectionMode == ConnectionMode.live;
    final kpis = _industryKpis[_selectedIndustry] ?? _industryKpis.values.first;

    return ListView(
      key: const Key('cockpit_list'),
      padding: const EdgeInsets.all(16),
      children: [
        Card(
          child: ListTile(
            leading: Icon(
              isLive ? Icons.cloud_done : Icons.offline_bolt,
              color: isLive ? ExecutiveTheme.emerald : ExecutiveTheme.amber,
            ),
            title: Text(isLive ? '已连接实时 FastAPI 服务' : '掌上驾驶舱 · 离线演示模式'),
            subtitle: Text(ctrl.statusNotice ?? 'Zero-PII 门控在线'),
            trailing: FilledButton.tonal(
              onPressed: widget.onConfigureServer,
              child: const Text('服务配置'),
            ),
          ),
        ),
        const SizedBox(height: 12),
        SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          child: Row(
            children: _industryKpis.keys.map((ind) {
              final selected = ind == _selectedIndustry;
              return Padding(
                padding: const EdgeInsets.only(right: 8),
                child: ChoiceChip(
                  key: Key('chip_industry_$ind'),
                  label: Text(ind),
                  selected: selected,
                  onSelected: (_) => setState(() => _selectedIndustry = ind),
                ),
              );
            }).toList(),
          ),
        ),
        const SizedBox(height: 12),
        Wrap(
          spacing: 10,
          runSpacing: 10,
          children: kpis.map((item) {
            return SizedBox(
              width: 175,
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(item.$1, style: const TextStyle(fontSize: 11, color: Colors.grey)),
                      const SizedBox(height: 6),
                      Text(
                        item.$2,
                        style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                      ),
                      const SizedBox(height: 4),
                      Text(
                        item.$3,
                        style: const TextStyle(fontSize: 11, color: ExecutiveTheme.sky),
                      ),
                    ],
                  ),
                ),
              ),
            );
          }).toList(),
        ),
        const SizedBox(height: 14),
        const Text(
          '经营异常红黄绿巡检预警卡 (3-Sigma + 孤立森林)',
          style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        _alertCard(
          level: 'CRITICAL · 红灯预警',
          color: ExecutiveTheme.coral,
          icon: Icons.error,
          title: 'ST_011 / ST_121 / ST_151 等 6 家门店利润结构倒挂',
          detail: '单维 3-Sigma 与孤立森林双重确认：毛成交正常但原料成本与补贴异常激增导致月亏 -4.6万。',
        ),
        _alertCard(
          level: 'HIGH · 黄灯关注',
          color: ExecutiveTheme.amber,
          icon: Icons.warning_amber,
          title: 'Display_Banner_Cold 与 SMS_Blast_Legacy 尾渠道持续负贡献',
          detail: '净 ROAS 低于盈亏平衡线，What-If 沙盘测算淘汰后全年净利可增厚 +¥26.57万。',
        ),
        _alertCard(
          level: 'HEALTHY · 绿灯稳健',
          color: ExecutiveTheme.emerald,
          icon: Icons.verified,
          title: '全盘数据清洗闭环与 Zero-PII 隐私门控 100% 通过',
          detail: 'MiniApp_Pickup 与 WeCom_Private 贡献前二净实收，180 店综合健康分 93.67/100。',
        ),
        const SizedBox(height: 14),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Expanded(
                      child: Text(
                        _showWaterfall
                            ? '手势缩放图表：What-If 利润桥瀑布图'
                            : '手势缩放图表：门店竞争与异常散点图',
                        style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 13),
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                    TextButton.icon(
                      key: const Key('btn_switch_cockpit_chart'),
                      onPressed: () => setState(() => _showWaterfall = !_showWaterfall),
                      icon: const Icon(Icons.swap_horiz, size: 18),
                      label: Text(_showWaterfall ? '切散点图' : '切瀑布图'),
                    ),
                  ],
                ),
                const Text(
                  '支持双指捏合缩放与拖拽平移查看细节（InteractiveViewer + CustomPainter）',
                  style: TextStyle(fontSize: 11, color: Colors.grey),
                ),
                const SizedBox(height: 8),
                if (_showWaterfall)
                  const InteractiveWaterfallChart(items: _waterfallData)
                else
                  const InteractiveStoreScatterChart(points: _scatterData),
              ],
            ),
          ),
        ),
        const SizedBox(height: 14),
        const Text(
          '五大行业一键演示分析',
          style: TextStyle(fontSize: 14, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 8),
        ...ctrl.demos.map(
          (d) => Card(
            child: ListTile(
              title: Text(d.title),
              subtitle: Text(d.industryDomain),
              trailing: const Icon(Icons.play_circle_fill, color: ExecutiveTheme.sky),
              onTap: () => widget.onLaunchDemo(d),
            ),
          ),
        ),
      ],
    );
  }

  Widget _alertCard({
    required String level,
    required Color color,
    required IconData icon,
    required String title,
    required String detail,
  }) {
    return Card(
      child: Container(
        decoration: BoxDecoration(
          border: Border(left: BorderSide(color: color, width: 4)),
        ),
        padding: const EdgeInsets.all(12),
        child: Row(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Icon(icon, color: color, size: 22),
            const SizedBox(width: 10),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    level,
                    style: TextStyle(fontSize: 11, fontWeight: FontWeight.bold, color: color),
                  ),
                  const SizedBox(height: 3),
                  Text(title, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 3),
                  Text(detail, style: const TextStyle(fontSize: 12)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
