import 'dart:math' as math;

import 'package:ba_agent_flutter/theme/executive_theme.dart';
import 'package:material_ui/material_ui.dart';

class WaterfallItem {
  const WaterfallItem({
    required this.label,
    required this.value,
    this.isTotal = false,
  });

  final String label;
  final double value;
  final bool isTotal;
}

class ScatterPoint {
  const ScatterPoint({
    required this.label,
    required this.x,
    required this.y,
    required this.isAnomaly,
  });

  final String label;
  final double x;
  final double y;
  final bool isAnomaly;
}

/// Gesture-zoomable & pannable native Profit Bridge Waterfall Chart.
class InteractiveWaterfallChart extends StatelessWidget {
  const InteractiveWaterfallChart({
    super.key,
    required this.items,
    this.height = 240,
  });

  final List<WaterfallItem> items;
  final double height;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return InteractiveViewer(
      minScale: 0.85,
      maxScale: 3.0,
      child: SizedBox(
        height: height,
        width: double.infinity,
        child: CustomPaint(
          painter: _WaterfallPainter(items: items, isDark: isDark),
        ),
      ),
    );
  }
}

class _WaterfallPainter extends CustomPainter {
  _WaterfallPainter({required this.items, required this.isDark});

  final List<WaterfallItem> items;
  final bool isDark;

  @override
  void paint(Canvas canvas, Size size) {
    if (items.isEmpty) return;
    const padLeft = 18.0;
    const padRight = 18.0;
    const padTop = 26.0;
    const padBottom = 38.0;
    final chartW = size.width - padLeft - padRight;
    final chartH = size.height - padTop - padBottom;
    if (chartW <= 20 || chartH <= 20) return;

    var running = 0.0;
    final starts = <double>[];
    final ends = <double>[];
    for (final it in items) {
      if (it.isTotal) {
        starts.add(0.0);
        ends.add(it.value);
        running = it.value;
      } else {
        starts.add(running);
        running += it.value;
        ends.add(running);
      }
    }

    var minVal = 0.0;
    var maxVal = 1.0;
    for (var i = 0; i < items.length; i++) {
      minVal = math.min(minVal, math.min(starts[i], ends[i]));
      maxVal = math.max(maxVal, math.max(starts[i], ends[i]));
    }
    final range = (maxVal - minVal).abs() < 1e-6 ? 1.0 : (maxVal - minVal) * 1.15;
    double toY(double v) => padTop + chartH * (1.0 - (v - minVal) / range);

    final gridPaint = Paint()
      ..color = isDark ? const Color(0xFF334155) : const Color(0xFFE2E8F0)
      ..strokeWidth = 1;
    final zeroY = toY(0.0);
    canvas.drawLine(Offset(padLeft, zeroY), Offset(size.width - padRight, zeroY), gridPaint);

    final slotW = chartW / items.length;
    final barW = slotW * 0.56;

    for (var i = 0; i < items.length; i++) {
      final it = items[i];
      final xCenter = padLeft + slotW * (i + 0.5);
      final y1 = toY(starts[i]);
      final y2 = toY(ends[i]);
      final top = math.min(y1, y2);
      final bottom = math.max(y1, y2);
      final color = it.isTotal
          ? ExecutiveTheme.navy
          : (it.value >= 0 ? ExecutiveTheme.emerald : ExecutiveTheme.coral);

      final rect = RRect.fromRectAndRadius(
        Rect.fromLTRB(xCenter - barW / 2, top, xCenter + barW / 2, math.max(bottom, top + 3)),
        const Radius.circular(5),
      );
      canvas.drawRRect(rect, Paint()..color = color);

      final valText = it.isTotal
          ? '${(it.value / 1000).toStringAsFixed(0)}k'
          : '${it.value >= 0 ? '+' : ''}${(it.value / 1000).toStringAsFixed(0)}k';
      final tpVal = TextPainter(
        text: TextSpan(
          text: valText,
          style: TextStyle(
            fontSize: 10,
            fontWeight: FontWeight.bold,
            color: isDark ? Colors.white : const Color(0xFF0F172A),
          ),
        ),
        textDirection: TextDirection.ltr,
      )..layout();
      tpVal.paint(canvas, Offset(xCenter - tpVal.width / 2, math.max(2, top - 14)));

      final tpLbl = TextPainter(
        text: TextSpan(
          text: it.label,
          style: TextStyle(
            fontSize: 10,
            color: isDark ? const Color(0xFFCBD5E1) : const Color(0xFF475569),
          ),
        ),
        textDirection: TextDirection.ltr,
      )..layout(maxWidth: slotW + 6);
      tpLbl.paint(canvas, Offset(xCenter - tpLbl.width / 2, size.height - padBottom + 8));
    }
  }

  @override
  bool shouldRepaint(covariant _WaterfallPainter oldDelegate) =>
      oldDelegate.items != items || oldDelegate.isDark != isDark;
}

/// Gesture-zoomable Store Competition Quadrant Scatter Plot (with anomaly highlights).
class InteractiveStoreScatterChart extends StatelessWidget {
  const InteractiveStoreScatterChart({
    super.key,
    required this.points,
    this.height = 240,
  });

  final List<ScatterPoint> points;
  final double height;

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return InteractiveViewer(
      minScale: 0.85,
      maxScale: 3.0,
      child: SizedBox(
        height: height,
        width: double.infinity,
        child: CustomPaint(
          painter: _ScatterPainter(points: points, isDark: isDark),
        ),
      ),
    );
  }
}

class _ScatterPainter extends CustomPainter {
  _ScatterPainter({required this.points, required this.isDark});

  final List<ScatterPoint> points;
  final bool isDark;

  @override
  void paint(Canvas canvas, Size size) {
    if (points.isEmpty) return;
    const pad = 26.0;
    final w = size.width - pad * 2;
    final h = size.height - pad * 2;
    if (w <= 20 || h <= 20) return;

    final xs = points.map((p) => p.x);
    final ys = points.map((p) => p.y);
    final minX = xs.reduce(math.min) * 0.9;
    final maxX = xs.reduce(math.max) * 1.08;
    final minY = ys.reduce(math.min) - 8000;
    final maxY = ys.reduce(math.max) + 8000;
    final meanX = xs.reduce((a, b) => a + b) / points.length;
    final meanY = ys.reduce((a, b) => a + b) / points.length;

    double toX(double x) => pad + w * ((x - minX) / math.max(1e-6, maxX - minX));
    double toY(double y) => pad + h * (1.0 - (y - minY) / math.max(1e-6, maxY - minY));

    final axisPaint = Paint()
      ..color = isDark ? const Color(0xFF475569) : const Color(0xFFCBD5E1)
      ..strokeWidth = 1.2;
    canvas.drawLine(Offset(toX(meanX), pad), Offset(toX(meanX), size.height - pad), axisPaint);
    canvas.drawLine(Offset(pad, toY(meanY)), Offset(size.width - pad, toY(meanY)), axisPaint);

    for (final p in points) {
      final center = Offset(toX(p.x), toY(p.y));
      final color = p.isAnomaly
          ? ExecutiveTheme.coral
          : (p.x >= meanX && p.y >= meanY ? ExecutiveTheme.emerald : ExecutiveTheme.sky);
      canvas.drawCircle(center, p.isAnomaly ? 7.0 : 5.0, Paint()..color = color.withValues(alpha: 0.85));
      if (p.isAnomaly) {
        canvas.drawCircle(
          center,
          10.0,
          Paint()
            ..color = ExecutiveTheme.coral.withValues(alpha: 0.35)
            ..style = PaintingStyle.stroke
            ..strokeWidth = 2,
        );
      }
    }
  }

  @override
  bool shouldRepaint(covariant _ScatterPainter oldDelegate) =>
      oldDelegate.points != points || oldDelegate.isDark != isDark;
}

/// Collapsible Python / DuckDB SQL syntax-highlighted code inspection card.
class SyntaxHighlightedCodeCard extends StatelessWidget {
  const SyntaxHighlightedCodeCard({
    super.key,
    required this.title,
    required this.code,
    this.initiallyExpanded = false,
  });

  final String title;
  final String code;
  final bool initiallyExpanded;

  static final RegExp _tokenRe = RegExp(
    r'(#[^\n]*)|("[^"]*"|'
    r"'[^']*'"
    r')|\b(def|return|import|from|for|in|if|else|with|as|SELECT|FROM|WHERE|GROUP|BY|LEFT|JOIN|ORDER|DESC|ASC|SUM|AVG)\b|\b(\d+(?:\.\d+)?)\b',
  );

  List<TextSpan> _highlight(String src) {
    final spans = <TextSpan>[];
    var cursor = 0;
    for (final m in _tokenRe.allMatches(src)) {
      if (m.start > cursor) {
        spans.add(TextSpan(text: src.substring(cursor, m.start)));
      }
      final tok = m.group(0)!;
      Color color;
      if (m.group(1) != null) {
        color = const Color(0xFF94A3B8); // comment
      } else if (m.group(2) != null) {
        color = const Color(0xFF34D399); // string
      } else if (m.group(3) != null) {
        color = const Color(0xFF38BDF8); // keyword / SQL
      } else {
        color = const Color(0xFFFBBF24); // number
      }
      spans.add(
        TextSpan(
          text: tok,
          style: TextStyle(color: color, fontWeight: FontWeight.w600),
        ),
      );
      cursor = m.end;
    }
    if (cursor < src.length) {
      spans.add(TextSpan(text: src.substring(cursor)));
    }
    return spans;
  }

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ExpansionTile(
        key: Key('code_tile_$title'),
        initiallyExpanded: initiallyExpanded,
        leading: const Icon(Icons.code, color: ExecutiveTheme.sky),
        title: Text(
          title,
          style: const TextStyle(fontSize: 13, fontWeight: FontWeight.bold),
        ),
        subtitle: const Text('点击展开 / 收起透明量化沙箱源码 (Python / DuckDB SQL)'),
        children: [
          Container(
            width: double.infinity,
            margin: const EdgeInsets.fromLTRB(12, 0, 12, 12),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFF020617),
              borderRadius: BorderRadius.circular(8),
            ),
            child: SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              child: SelectableText.rich(
                TextSpan(
                  style: const TextStyle(
                    fontFamily: 'monospace',
                    fontSize: 12,
                    height: 1.5,
                    color: Color(0xFFE2E8F0),
                  ),
                  children: _highlight(code),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
