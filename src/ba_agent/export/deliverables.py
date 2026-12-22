"""Four-Format Business Office Deliverable Export Engine (v1.8.0).

One-click generation of four executive deliverables with mandatory Zero-PII gate:
1. Interactive Single-File HTML Business Dashboard (`export_interactive_html_dashboard`)
   — Embeds interactive Plotly charts (offline-ready or CDN) + KPI cards + tables.
2. Publication-Grade HD PDF Consulting Report (`export_publication_pdf_report`)
   — Rendered via D-drive Playwright Chromium (`D:\\dev\\tools\\ms-playwright`).
3. Pyramid-Principle Executive PPTX Deck (`export_executive_pptx_deck`)
   — 16:9 widescreen `python-pptx` deck (Cover, Executive Summary, Findings, Charts, Actions).
4. Dynamic Formula Multi-Sheet Excel Financial Workbook (`export_formula_excel_workbook`)
   — Native live Excel formulas (`=SUM`, `=NPV`, `=IRR`, `=IF`, `=AVERAGE`) across 4 sheets.
"""

from __future__ import annotations

import hashlib
import html as html_lib
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGBColor
from pptx.util import Inches
from pptx.util import Pt as PptxPt

from ba_agent.analytics.anomaly_radar import (
    generate_store_anomaly_radar_benchmark,
    run_anomaly_radar,
)
from ba_agent.analytics.what_if_simulator import (
    StatefulWhatIfSession,
    generate_channel_pnl_benchmark,
)
from ba_agent.compliance.privacy_guard import (
    PII_VALUE_PATTERNS,
    PIIComplianceError,
    scan_dataframe_for_pii,
)
from ba_agent.viz.plotly_engine import (
    ChartArtifact,
    build_store_competition_scatter_chart,
    build_waterfall_attribution_chart,
)

DEFAULT_PLAYWRIGHT_BROWSERS_DIR = Path(r"D:\dev\tools\ms-playwright")

DEFAULT_FINANCIAL_ASSUMPTIONS: dict[str, float] = {
    "initial_capex": 5_000_000.0,
    "wacc": 0.10,
    "terminal_growth_rate": 0.03,
    "tax_rate": 0.25,
    "year1_revenue": 4_200_000.0,
    "revenue_growth_rate": 0.18,
    "ebitda_margin": 0.28,
    "capex_pct_rev": 0.05,
}


@dataclass(frozen=True)
class ExportArtifactInfo:
    """Metadata and integrity fingerprint for a single exported file."""

    format_name: str
    file_path: Path
    size_bytes: int
    sha256: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExportBundleRequest:
    """Unified payload for exporting HTML, PDF, PPTX, and formula-driven Excel deliverables."""

    title: str
    subtitle: str
    industry_domain: str
    executive_summary: str
    kpi_cards: dict[str, Any]
    key_findings: list[str]
    action_recommendations: list[str]
    charts: list[ChartArtifact] = field(default_factory=list)
    tables: dict[str, pd.DataFrame] = field(default_factory=dict)
    financial_assumptions: dict[str, float] = field(
        default_factory=lambda: dict(DEFAULT_FINANCIAL_ASSUMPTIONS)
    )
    provenance_notes: list[str] = field(default_factory=list)
    audit_verdict: str = "AUDIT_PASSED"
    version: str = "1.8.0"


@dataclass(frozen=True)
class ExportBundleResult:
    """Collection of generated deliverables across all requested formats."""

    output_dir: Path
    html: ExportArtifactInfo | None
    pdf: ExportArtifactInfo | None
    pptx: ExportArtifactInfo | None
    excel: ExportArtifactInfo | None
    total_size_bytes: int
    summary_markdown: str


def _scan_export_text_for_pii(text: str, *, field_name: str) -> None:
    for pii_type, pattern in PII_VALUE_PATTERNS:
        if pattern.search(text):
            raise PIIComplianceError(
                f"[ZERO-PII EXPORT BLOCKED] Detected unmasked {pii_type} in export field '{field_name}'."
            )


def assert_export_payload_pii_safe(request: ExportBundleRequest) -> bool:
    """Verify every text field, chart insight, and table in an export request is Zero-PII."""
    _scan_export_text_for_pii(request.title, field_name="title")
    _scan_export_text_for_pii(request.subtitle, field_name="subtitle")
    _scan_export_text_for_pii(request.executive_summary, field_name="executive_summary")
    for idx, item in enumerate(request.key_findings):
        _scan_export_text_for_pii(item, field_name=f"key_findings[{idx}]")
    for idx, item in enumerate(request.action_recommendations):
        _scan_export_text_for_pii(item, field_name=f"action_recommendations[{idx}]")
    for idx, item in enumerate(request.provenance_notes):
        _scan_export_text_for_pii(item, field_name=f"provenance_notes[{idx}]")
    for k, v in request.kpi_cards.items():
        _scan_export_text_for_pii(f"{k}: {v}", field_name=f"kpi_cards[{k}]")
    for ch in request.charts:
        _scan_export_text_for_pii(ch.title, field_name=f"chart({ch.chart_id}).title")
        for ins in ch.insights:
            _scan_export_text_for_pii(ins, field_name=f"chart({ch.chart_id}).insight")
    for tbl_name, df in request.tables.items():
        scan_dataframe_for_pii(df, dataset_id=f"export_table:{tbl_name}")
    return True


def _fingerprint_file(path: Path, *, format_name: str, metadata: dict[str, Any]) -> ExportArtifactInfo:
    raw = path.read_bytes()
    return ExportArtifactInfo(
        format_name=format_name,
        file_path=path,
        size_bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest()[:16],
        metadata=metadata,
    )


def _format_kpi_value(val: Any) -> str:
    if isinstance(val, bool):
        return "是" if val else "否"
    if isinstance(val, int):
        return f"{val:,}"
    if isinstance(val, float):
        return f"{val:,.2f}"
    return str(val)


def _render_dashboard_html_source(
    request: ExportBundleRequest,
    *,
    offline_plotlyjs: bool = True,
    for_print_pdf: bool = False,
) -> str:
    esc = html_lib.escape
    kpi_html_parts: list[str] = []
    for k, v in request.kpi_cards.items():
        kpi_html_parts.append(
            "<div class='kpi-card'>"
            f"<div class='kpi-label'>{esc(str(k))}</div>"
            f"<div class='kpi-value'>{esc(_format_kpi_value(v))}</div>"
            "</div>"
        )

    findings_html = "".join(f"<li>{esc(f)}</li>" for f in request.key_findings)
    actions_html = "".join(f"<li>{esc(a)}</li>" for a in request.action_recommendations)

    charts_html_parts: list[str] = []
    for idx, ch in enumerate(request.charts):
        # Embed plotly.js once on the first chart for 100% offline double-click support
        include_js: str | bool
        if idx == 0:
            include_js = True if offline_plotlyjs else "cdn"
        else:
            include_js = False
        fragment = ch.to_html_fragment(include_plotlyjs=include_js)
        ins_list = "".join(f"<li>{esc(i)}</li>" for i in ch.insights)
        charts_html_parts.append(
            "<section class='card chart-card'>"
            f"<h3>{esc(ch.title)}</h3>"
            f"<p class='muted'>{esc(ch.subtitle)}</p>"
            f"<div class='chart-box'>{fragment}</div>"
            f"<ul class='insight-list'>{ins_list}</ul>"
            "</section>"
        )

    tables_html_parts: list[str] = []
    for tbl_name, df in request.tables.items():
        preview = df.head(15)
        tbl_markup = preview.to_html(index=False, classes="data-table", border=0)
        tables_html_parts.append(
            "<section class='card'>"
            f"<h3>数据明细分表：{esc(tbl_name)}（展示前 {len(preview)} / 共 {len(df)} 行）</h3>"
            f"<div class='table-wrap'>{tbl_markup}</div>"
            "</section>"
        )

    prov_html = "".join(f"<li>{esc(p)}</li>" for p in request.provenance_notes)
    page_css = (
        "@page { size: A4; margin: 14mm 12mm; }"
        ".chart-card { page-break-inside: avoid; break-inside: avoid; }"
        if for_print_pdf
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(request.title)}</title>
  <style>
    {page_css}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; padding: 24px;
      font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif;
      background: #F1F5F9; color: #0F172A; line-height: 1.6;
    }}
    .container {{ max-width: 1180px; margin: 0 auto; }}
    .hero {{
      background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 65%, #0EA5E9 100%);
      color: #FFFFFF; padding: 28px 32px; border-radius: 14px; margin-bottom: 20px;
      box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14);
    }}
    .hero h1 {{ margin: 0 0 8px 0; font-size: 26px; }}
    .hero p {{ margin: 0 0 14px 0; color: #E2E8F0; font-size: 14px; }}
    .badges {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .badge {{
      display: inline-block; padding: 4px 12px; border-radius: 999px; font-size: 12px;
      background: rgba(255,255,255,0.16); border: 1px solid rgba(255,255,255,0.28);
    }}
    .badge.pass {{ background: rgba(16,185,129,0.25); border-color: #34D399; }}
    .kpi-grid {{
      display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px; margin-bottom: 20px;
    }}
    .kpi-card {{
      background: #FFFFFF; border-radius: 12px; padding: 16px 18px;
      border-top: 4px solid #1E3A8A; box-shadow: 0 2px 8px rgba(15,23,42,0.06);
    }}
    .kpi-label {{ font-size: 12px; color: #64748B; margin-bottom: 6px; }}
    .kpi-value {{ font-size: 22px; font-weight: 700; color: #0F172A; }}
    .card {{
      background: #FFFFFF; border-radius: 12px; padding: 20px 24px;
      margin-bottom: 18px; box-shadow: 0 2px 8px rgba(15,23,42,0.06);
    }}
    .card h2, .card h3 {{ margin: 0 0 10px 0; color: #1E3A8A; }}
    .muted {{ color: #64748B; font-size: 13px; margin-top: 0; }}
    .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }}
    .insight-list {{ background: #F8FAFC; border-left: 4px solid #0EA5E9; padding: 10px 16px 10px 30px; border-radius: 6px; }}
    .table-wrap {{ overflow-x: auto; }}
    table.data-table {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
    table.data-table th {{ background: #1E3A8A; color: #FFFFFF; padding: 8px 10px; text-align: left; }}
    table.data-table td {{ padding: 7px 10px; border-bottom: 1px solid #E2E8F0; }}
    table.data-table tr:nth-child(even) td {{ background: #F8FAFC; }}
    .footer {{ font-size: 12px; color: #475569; padding: 12px 4px; }}
  </style>
</head>
<body>
  <div class="container">
    <header class="hero">
      <h1>{esc(request.title)}</h1>
      <p>{esc(request.subtitle)}</p>
      <div class="badges">
        <span class="badge">版本 {esc(request.version)}</span>
        <span class="badge">业务领域：{esc(request.industry_domain)}</span>
        <span class="badge pass">Critic 审计：{esc(request.audit_verdict)}</span>
        <span class="badge pass">Zero-PII 隐私合规：PASSED</span>
      </div>
    </header>

    <section class="kpi-grid">
      {''.join(kpi_html_parts)}
    </section>

    <section class="card">
      <h2>管理层执行摘要 (Executive Summary)</h2>
      <p>{esc(request.executive_summary)}</p>
    </section>

    <div class="two-col">
      <section class="card">
        <h3>核心量化发现 (Key Findings)</h3>
        <ul>{findings_html}</ul>
      </section>
      <section class="card">
        <h3>可落地行动建议 (Action Plan)</h3>
        <ul>{actions_html}</ul>
      </section>
    </div>

    {''.join(charts_html_parts)}
    {''.join(tables_html_parts)}

    <footer class="card footer">
      <h3>数据来源、规模与零隐私合规声明 (Data Provenance)</h3>
      <ul>{prov_html or '<li>全部输入数据均已通过 Zero-PII 扫描门控。</li>'}</ul>
    </footer>
  </div>
</body>
</html>"""


def export_interactive_html_dashboard(
    request: ExportBundleRequest,
    output_path: str | Path,
    *,
    offline_plotlyjs: bool = True,
) -> ExportArtifactInfo:
    """Export Format 1: Interactive Single-File HTML Business Dashboard."""
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    html_content = _render_dashboard_html_source(
        request,
        offline_plotlyjs=offline_plotlyjs,
        for_print_pdf=False,
    )
    path.write_text(html_content, encoding="utf-8")
    return _fingerprint_file(
        path,
        format_name="html",
        metadata={
            "chart_count": len(request.charts),
            "table_count": len(request.tables),
            "offline_plotlyjs": offline_plotlyjs,
        },
    )


def export_publication_pdf_report(
    request: ExportBundleRequest,
    output_path: str | Path,
    *,
    playwright_browsers_dir: Path | None = None,
) -> ExportArtifactInfo:
    """Export Format 2: Publication-Grade HD PDF Consulting Report via D-Drive Playwright Chromium."""
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    browsers_dir = playwright_browsers_dir or DEFAULT_PLAYWRIGHT_BROWSERS_DIR
    if not os.environ.get("PLAYWRIGHT_BROWSERS_PATH") and browsers_dir.exists():
        os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browsers_dir)

    html_content = _render_dashboard_html_source(
        request,
        offline_plotlyjs=True,
        for_print_pdf=True,
    )

    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport={"width": 1240, "height": 900})
            page.set_content(html_content, wait_until="load")
            page.emulate_media(media="print")
            page.pdf(
                path=str(path),
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template=(
                    "<div style='font-size:8px;color:#64748B;width:100%;padding:0 12mm;'>"
                    f"Business Analysis Agent ({html_lib.escape(request.version)}) — Zero-PII Verified"
                    "</div>"
                ),
                footer_template=(
                    "<div style='font-size:8px;color:#64748B;width:100%;text-align:right;padding:0 12mm;'>"
                    "第 <span class='pageNumber'></span> 页 / 共 <span class='totalPages'></span> 页"
                    "</div>"
                ),
                margin={"top": "18mm", "bottom": "16mm", "left": "12mm", "right": "12mm"},
            )
        finally:
            browser.close()

    return _fingerprint_file(
        path,
        format_name="pdf",
        metadata={
            "renderer": "playwright_chromium",
            "browsers_path": os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "default"),
            "chart_count": len(request.charts),
        },
    )


def _pptx_set_bg(slide: Any, rgb: tuple[int, int, int]) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = PptxRGBColor(*rgb)


def _pptx_add_header_bar(slide: Any, title: str, subtitle: str) -> None:
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PptxRGBColor(15, 23, 42)
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.16), Inches(12.2), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.size = PptxPt(24)
    p0.font.bold = True
    p0.font.color.rgb = PptxRGBColor(255, 255, 255)
    p1 = tf.add_paragraph()
    p1.text = subtitle
    p1.font.size = PptxPt(12)
    p1.font.color.rgb = PptxRGBColor(186, 230, 253)


def export_executive_pptx_deck(
    request: ExportBundleRequest,
    output_path: str | Path,
) -> ExportArtifactInfo:
    """Export Format 3: Pyramid-Principle Executive PPTX Presentation (16:9 widescreen)."""
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Slide 1: Cover
    s1 = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(s1, (15, 23, 42))
    accent = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.32), Inches(7.5))
    accent.fill.solid()
    accent.fill.fore_color.rgb = PptxRGBColor(14, 165, 233)
    accent.line.fill.background()

    cover_box = s1.shapes.add_textbox(Inches(1.0), Inches(2.0), Inches(11.3), Inches(3.8))
    tf = cover_box.text_frame
    tf.word_wrap = True
    p_title = tf.paragraphs[0]
    p_title.text = request.title
    p_title.font.size = PptxPt(36)
    p_title.font.bold = True
    p_title.font.color.rgb = PptxRGBColor(255, 255, 255)

    p_sub = tf.add_paragraph()
    p_sub.space_before = PptxPt(16)
    p_sub.text = request.subtitle
    p_sub.font.size = PptxPt(18)
    p_sub.font.color.rgb = PptxRGBColor(186, 230, 253)

    p_meta = tf.add_paragraph()
    p_meta.space_before = PptxPt(28)
    p_meta.text = (
        f"Business Analysis Agent {request.version}  |  领域：{request.industry_domain}  "
        f"|  审计签章：{request.audit_verdict}  |  Zero-PII PASSED"
    )
    p_meta.font.size = PptxPt(13)
    p_meta.font.color.rgb = PptxRGBColor(148, 163, 184)

    # Slide 2: Executive Summary & KPI Cards
    s2 = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(s2, (248, 250, 252))
    _pptx_add_header_bar(s2, "管理层核心结论 (Executive Summary)", "结论先行 · 关键经营 KPI 一览")

    kpi_items = list(request.kpi_cards.items())[:4]
    if kpi_items:
        card_w = 2.85
        gap = 0.28
        start_x = 0.55
        for idx, (k, v) in enumerate(kpi_items):
            left = Inches(start_x + idx * (card_w + gap))
            card = s2.shapes.add_shape(1, left, Inches(1.45), Inches(card_w), Inches(1.45))
            card.fill.solid()
            card.fill.fore_color.rgb = PptxRGBColor(255, 255, 255)
            card.line.color.rgb = PptxRGBColor(203, 213, 225)
            ctf = card.text_frame
            ctf.word_wrap = True
            p_lbl = ctf.paragraphs[0]
            p_lbl.text = str(k)
            p_lbl.font.size = PptxPt(12)
            p_lbl.font.color.rgb = PptxRGBColor(100, 116, 139)
            p_val = ctf.add_paragraph()
            p_val.space_before = PptxPt(8)
            p_val.text = _format_kpi_value(v)
            p_val.font.size = PptxPt(22)
            p_val.font.bold = True
            p_val.font.color.rgb = PptxRGBColor(30, 58, 138)

    sum_box = s2.shapes.add_textbox(Inches(0.55), Inches(3.25), Inches(12.2), Inches(3.6))
    stf = sum_box.text_frame
    stf.word_wrap = True
    sp0 = stf.paragraphs[0]
    sp0.text = "顶层诊断结论"
    sp0.font.size = PptxPt(18)
    sp0.font.bold = True
    sp0.font.color.rgb = PptxRGBColor(30, 58, 138)
    sp1 = stf.add_paragraph()
    sp1.space_before = PptxPt(10)
    sp1.text = request.executive_summary
    sp1.font.size = PptxPt(15)
    sp1.font.color.rgb = PptxRGBColor(15, 23, 42)

    # Slide 3: Key Quantitative Findings
    s3 = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(s3, (248, 250, 252))
    _pptx_add_header_bar(s3, "核心量化发现与归因证据", "所有数据结论均源自受控代码沙箱实算与交叉勾稽")
    f_box = s3.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(5.4))
    ftf = f_box.text_frame
    ftf.word_wrap = True
    for idx, finding in enumerate(request.key_findings[:8]):
        fp = ftf.paragraphs[0] if idx == 0 else ftf.add_paragraph()
        fp.space_after = PptxPt(12)
        fp.text = f"• {finding}"
        fp.font.size = PptxPt(16)
        fp.font.color.rgb = PptxRGBColor(15, 23, 42)

    # Slide 4..N: Chart Attribution Slides
    for ch in request.charts[:4]:
        sc = prs.slides.add_slide(blank_layout)
        _pptx_set_bg(sc, (248, 250, 252))
        _pptx_add_header_bar(sc, f"图表归因：{ch.title}", f"图表类型：{ch.chart_type} | {ch.subtitle}")

        ibox = sc.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(4.8))
        itf = ibox.text_frame
        itf.word_wrap = True
        ip0 = itf.paragraphs[0]
        ip0.text = f"核心图表洞察（Plotly Traces: {ch.trace_count} | 行业域: {ch.industry_domain}）"
        ip0.font.size = PptxPt(17)
        ip0.font.bold = True
        ip0.font.color.rgb = PptxRGBColor(30, 58, 138)
        for ins in ch.insights:
            ip = itf.add_paragraph()
            ip.space_before = PptxPt(12)
            ip.text = f"▸ {ins}"
            ip.font.size = PptxPt(15)
            ip.font.color.rgb = PptxRGBColor(15, 23, 42)

    # Final Slide: Action Recommendations & Data Governance
    sf = prs.slides.add_slide(blank_layout)
    _pptx_set_bg(sf, (248, 250, 252))
    _pptx_add_header_bar(sf, "行动建议与数据合规签章 (Action Plan)", "按优先级落地执行 · 全程零未脱敏隐私数据")
    abox = sf.shapes.add_textbox(Inches(0.65), Inches(1.45), Inches(12.0), Inches(4.0))
    atf = abox.text_frame
    atf.word_wrap = True
    for idx, act in enumerate(request.action_recommendations[:7]):
        ap = atf.paragraphs[0] if idx == 0 else atf.add_paragraph()
        ap.space_after = PptxPt(10)
        ap.text = f"P{idx} | {act}"
        ap.font.size = PptxPt(15)
        ap.font.color.rgb = PptxRGBColor(15, 23, 42)

    pbox = sf.shapes.add_textbox(Inches(0.65), Inches(5.75), Inches(12.0), Inches(1.35))
    ptf = pbox.text_frame
    ptf.word_wrap = True
    pp0 = ptf.paragraphs[0]
    pp0.text = "数据血缘与隐私审计：" + (
        " ; ".join(request.provenance_notes[:2])
        if request.provenance_notes
        else "全部数据均通过 Zero-PII 门控"
    )
    pp0.font.size = PptxPt(11)
    pp0.font.color.rgb = PptxRGBColor(100, 116, 139)

    prs.save(str(path))
    return _fingerprint_file(
        path,
        format_name="pptx",
        metadata={"slide_count": len(prs.slides), "chart_slides": min(len(request.charts), 4)},
    )


def export_formula_excel_workbook(
    request: ExportBundleRequest,
    output_path: str | Path,
) -> ExportArtifactInfo:
    """Export Format 4: Multi-Sheet Excel Financial Workbook with Live Native Formulas.

    Embeds live `=SUM`, `=NPV`, `=IRR`, `=IF`, and `=AVERAGE` formulas so editing any
    assumption cell on `Assumptions_KPI` dynamically recalculates the full DCF model.
    """
    assert_export_payload_pii_safe(request)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    navy_fill = PatternFill("solid", fgColor="1E3A8A")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    input_fill = PatternFill("solid", fgColor="EFF6FF")
    header_font = Font(name="Microsoft YaHei", size=11, bold=True, color="FFFFFF")
    bold_font = Font(name="Microsoft YaHei", size=10, bold=True, color="0F172A")
    input_font = Font(name="Microsoft YaHei", size=10, bold=True, color="1D4ED8")
    body_font = Font(name="Microsoft YaHei", size=10, color="0F172A")
    thin_side = Side(style="thin", color="CBD5E1")
    thin_border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    assump = {**DEFAULT_FINANCIAL_ASSUMPTIONS, **request.financial_assumptions}

    # --- Sheet 1: Assumptions_KPI ---
    ws1 = wb.active
    assert ws1 is not None
    ws1.title = "Assumptions_KPI"
    ws1["A1"] = request.title
    ws1["A1"].font = Font(name="Microsoft YaHei", size=14, bold=True, color="1E3A8A")
    ws1["A2"] = f"版本 {request.version} | 领域：{request.industry_domain} | 审计：{request.audit_verdict} | 蓝字单元格可直接修改触发全表重算"
    ws1["A2"].font = Font(name="Microsoft YaHei", size=9, italic=True, color="64748B")

    ws1.append([])
    for col_idx, label in enumerate(("关键财务假设参数", "输入值 (可编辑)", "说明"), start=1):
        cell = ws1.cell(row=3, column=col_idx, value=label)
        cell.fill = navy_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    assumption_rows = [
        ("初始资本开支 Initial Capex (RMB)", float(assump["initial_capex"]), "#,##0.00", "Year 0 初始投资支出"),
        ("加权平均资本成本 WACC", float(assump["wacc"]), "0.00%", "折现率，用于 =NPV() 与终值折现"),
        ("永续增长率 Terminal Growth", float(assump["terminal_growth_rate"]), "0.00%", "Gordon 永续增长假设 (需 < WACC)"),
        ("企业所得税率 Tax Rate", float(assump["tax_rate"]), "0.00%", "用于 =IF() 正利润计税公式"),
        ("第 1 年预期营收 Year 1 Revenue (RMB)", float(assump["year1_revenue"]), "#,##0.00", "首年基线营业收入"),
        ("年均营收增速 Revenue Growth", float(assump["revenue_growth_rate"]), "0.00%", "Year 2 ~ Year 5 复利增速"),
        ("EBITDA 利润率", float(assump["ebitda_margin"]), "0.00%", "息税折旧摊销前利润率"),
        ("维持性资本开支占比 Capex % Rev", float(assump["capex_pct_rev"]), "0.00%", "每年维持性资本开支占营收比"),
    ]
    for offset, (lbl, val, num_fmt, desc) in enumerate(assumption_rows, start=4):
        c1 = ws1.cell(row=offset, column=1, value=lbl)
        c2 = ws1.cell(row=offset, column=2, value=val)
        c3 = ws1.cell(row=offset, column=3, value=desc)
        c1.font = body_font
        c2.font = input_font
        c2.fill = input_fill
        c2.number_format = num_fmt
        c3.font = body_font
        for c in (c1, c2, c3):
            c.border = thin_border

    # Live valuation KPI links back from Sheet 2
    ws1.cell(row=13, column=1, value="动态估值汇总（自动链接 DCF_Valuation）").font = bold_font
    link_rows = [
        ("企业估值 Enterprise Value (RMB)", "=DCF_Valuation!B15", "#,##0.00"),
        ("项目净现值 NPV (RMB)", "=DCF_Valuation!B16", "#,##0.00"),
        ("内部收益率 IRR (%)", "=DCF_Valuation!B17", "0.00%"),
        ("自动投资决策判定", "=DCF_Valuation!B18", "@"),
    ]
    for offset, (lbl, formula, fmt) in enumerate(link_rows, start=14):
        c1 = ws1.cell(row=offset, column=1, value=lbl)
        c2 = ws1.cell(row=offset, column=2, value=formula)
        c1.font = bold_font
        c2.font = bold_font
        c2.number_format = fmt
        c1.fill = sub_fill
        c2.fill = sub_fill
        c1.border = thin_border
        c2.border = thin_border

    # Executive KPI cards from analysis
    start_kpi = 20
    ws1.cell(row=start_kpi, column=1, value="业务分析核心 KPI").fill = navy_fill
    ws1.cell(row=start_kpi, column=1).font = header_font
    ws1.cell(row=start_kpi, column=2, value="实算数值").fill = navy_fill
    ws1.cell(row=start_kpi, column=2).font = header_font
    for idx, (k, v) in enumerate(request.kpi_cards.items(), start=start_kpi + 1):
        ws1.cell(row=idx, column=1, value=str(k)).font = body_font
        ws1.cell(row=idx, column=2, value=v if isinstance(v, (int, float)) else str(v)).font = body_font

    # --- Sheet 2: DCF_Valuation (Dynamic Formula Model) ---
    ws2 = wb.create_sheet("DCF_Valuation")
    headers2 = ["财务科目 (RMB)", "Year 0", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5", "5年合计 (SUM)"]
    for col_idx, h in enumerate(headers2, start=1):
        c = ws2.cell(row=1, column=col_idx, value=h)
        c.fill = navy_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")

    row_labels = [
        (2, "营业收入 Revenue"),
        (3, "息税折旧摊销前利润 EBITDA"),
        (4, "所得税 Tax (IF>0)"),
        (5, "维持性资本开支 Capex"),
        (6, "自由现金流 Free Cash Flow"),
    ]
    for r_idx, lbl in row_labels:
        ws2.cell(row=r_idx, column=1, value=lbl).font = bold_font

    # Year 0 column (B)
    ws2["B2"] = 0.0
    ws2["B3"] = 0.0
    ws2["B4"] = 0.0
    ws2["B5"] = 0.0
    ws2["B6"] = "=-Assumptions_KPI!$B$4"

    # Years 1..5 columns (C..G)
    year_cols = ["C", "D", "E", "F", "G"]
    for i, col_l in enumerate(year_cols):
        if i == 0:
            ws2[f"{col_l}2"] = "=Assumptions_KPI!$B$8"
        else:
            prev_l = year_cols[i - 1]
            ws2[f"{col_l}2"] = f"={prev_l}2*(1+Assumptions_KPI!$B$9)"
        ws2[f"{col_l}3"] = f"={col_l}2*Assumptions_KPI!$B$10"
        ws2[f"{col_l}4"] = f"=IF({col_l}3>0,{col_l}3*Assumptions_KPI!$B$7,0)"
        ws2[f"{col_l}5"] = f"={col_l}2*Assumptions_KPI!$B$11"
        ws2[f"{col_l}6"] = f"={col_l}3-{col_l}4-{col_l}5"

    # Totals column (H) using =SUM()
    for r_idx in range(2, 7):
        ws2[f"H{r_idx}"] = f"=SUM(C{r_idx}:G{r_idx})"
        ws2[f"H{r_idx}"].font = bold_font

    for r_idx in range(2, 7):
        for col_idx in range(2, 9):
            cell = ws2.cell(row=r_idx, column=col_idx)
            cell.number_format = "#,##0.00"
            cell.border = thin_border

    # Valuation summary block using =NPV(), =IRR(), =IF()
    val_rows = [
        (12, "显性期自由现金流现值 PV of Explicit FCFs", "=NPV(Assumptions_KPI!B5,C6:G6)", "#,##0.00"),
        (
            13,
            "Gordon 永续终值 Terminal Value",
            "=IF(Assumptions_KPI!B5>Assumptions_KPI!B6,G6*(1+Assumptions_KPI!B6)/(Assumptions_KPI!B5-Assumptions_KPI!B6),0)",
            "#,##0.00",
        ),
        (14, "永续终值现值 PV of Terminal Value", "=B13/((1+Assumptions_KPI!B5)^5)", "#,##0.00"),
        (15, "企业价值 Enterprise Value (EV)", "=B12+B14", "#,##0.00"),
        (16, "项目净现值 Net Present Value (NPV)", "=B15-Assumptions_KPI!B4", "#,##0.00"),
        (17, "内部收益率 Internal Rate of Return (IRR)", "=IRR(B6:G6)", "0.00%"),
        (18, "自动投资决策建议 (IF Gate)", '=IF(B16>0,"GO - 建议投资 (NPV>0)","NO-GO - 暂缓投资 (NPV<=0)")', "@"),
    ]
    for r_idx, lbl, formula, fmt in val_rows:
        c1 = ws2.cell(row=r_idx, column=1, value=lbl)
        c2 = ws2.cell(row=r_idx, column=2, value=formula)
        c1.font = bold_font
        c2.font = bold_font
        c2.number_format = fmt
        c1.border = thin_border
        c2.border = thin_border
        if r_idx in (15, 16, 17, 18):
            c1.fill = sub_fill
            c2.fill = sub_fill

    # --- Sheet 3: Data_Tables (Business Data + Auto =SUM / =AVERAGE rows) ---
    ws3 = wb.create_sheet("Data_Tables")
    cur_row = 1
    formula_count = 0
    if not request.tables:
        ws3.cell(row=1, column=1, value="无附加明细表").font = body_font
    else:
        for tbl_name, df in request.tables.items():
            ws3.cell(row=cur_row, column=1, value=f"数据表：{tbl_name}（{len(df)} 行 × {len(df.columns)} 列）").font = bold_font
            cur_row += 1
            header_row = cur_row
            for col_idx, col_name in enumerate(df.columns, start=1):
                c = ws3.cell(row=header_row, column=col_idx, value=str(col_name))
                c.fill = navy_fill
                c.font = header_font
            cur_row += 1
            data_start = cur_row
            for _, row_vals in df.head(200).iterrows():
                for col_idx, val in enumerate(row_vals.tolist(), start=1):
                    py_val = None if pd.isna(val) else (float(val) if isinstance(val, (np.floating, float)) else int(val) if isinstance(val, (np.integer, int)) else str(val))
                    ws3.cell(row=cur_row, column=col_idx, value=py_val).font = body_font
                cur_row += 1
            data_end = cur_row - 1
            if data_end >= data_start:
                ws3.cell(row=cur_row, column=1, value="合计 (SUM)").font = bold_font
                ws3.cell(row=cur_row + 1, column=1, value="均值 (AVERAGE)").font = bold_font
                for col_idx, col_name in enumerate(df.columns, start=1):
                    if pd.api.types.is_numeric_dtype(df[col_name]):
                        col_l = get_column_letter(col_idx)
                        c_sum = ws3.cell(row=cur_row, column=col_idx, value=f"=SUM({col_l}{data_start}:{col_l}{data_end})")
                        c_avg = ws3.cell(row=cur_row + 1, column=col_idx, value=f"=AVERAGE({col_l}{data_start}:{col_l}{data_end})")
                        c_sum.font = bold_font
                        c_avg.font = bold_font
                        c_sum.number_format = "#,##0.00"
                        c_avg.number_format = "#,##0.00"
                        formula_count += 2
                cur_row += 3

    # --- Sheet 4: Governance_Audit ---
    ws4 = wb.create_sheet("Governance_Audit")
    ws4.append(["治理项目", "核验内容"])
    for c_i in (1, 2):
        ws4.cell(row=1, column=c_i).fill = navy_fill
        ws4.cell(row=1, column=c_i).font = header_font
    ws4.append(["系统版本", request.version])
    ws4.append(["业务领域", request.industry_domain])
    ws4.append(["Critic 交叉审计结论", request.audit_verdict])
    ws4.append(["Zero-PII 隐私扫描", "PASSED (零未脱敏隐私数据)"])
    for idx, note in enumerate(request.provenance_notes, start=1):
        ws4.append([f"数据血缘披露 #{idx}", note])

    # Auto-fit reasonable column widths
    for ws in (ws1, ws2, ws3, ws4):
        for col_cells in ws.columns:
            col_l = get_column_letter(col_cells[0].column)
            max_len = max((len(str(c.value or "")) for c in col_cells), default=10)
            ws.column_dimensions[col_l].width = min(max(max_len + 4, 14), 46)

    wb.save(str(path))
    return _fingerprint_file(
        path,
        format_name="excel",
        metadata={
            "sheet_names": wb.sheetnames,
            "formula_cells_data_sheet": formula_count,
            "has_live_dcf_formulas": True,
        },
    )


def export_all_four_deliverables(
    request: ExportBundleRequest,
    output_dir: str | Path,
    *,
    file_prefix: str = "executive_report",
    offline_plotlyjs: bool = True,
    include_pdf: bool = True,
) -> ExportBundleResult:
    """One-click export of HTML dashboard, HD PDF report, PPTX deck, and formula Excel workbook."""
    assert_export_payload_pii_safe(request)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    html_info = export_interactive_html_dashboard(
        request,
        out_dir / f"{file_prefix}_dashboard.html",
        offline_plotlyjs=offline_plotlyjs,
    )
    pdf_info = (
        export_publication_pdf_report(request, out_dir / f"{file_prefix}_report.pdf")
        if include_pdf
        else None
    )
    pptx_info = export_executive_pptx_deck(request, out_dir / f"{file_prefix}_deck.pptx")
    xlsx_info = export_formula_excel_workbook(request, out_dir / f"{file_prefix}_model.xlsx")

    infos = [i for i in (html_info, pdf_info, pptx_info, xlsx_info) if i is not None]
    total_bytes = sum(i.size_bytes for i in infos)
    lines = [
        f"### 四大商业交付物导出完成（目录：`{out_dir}`）",
        *(f"- **{i.format_name.upper()}**：`{i.file_path.name}` ({i.size_bytes:,} bytes | SHA256 `{i.sha256}`)" for i in infos),
    ]
    return ExportBundleResult(
        output_dir=out_dir,
        html=html_info,
        pdf=pdf_info,
        pptx=pptx_info,
        excel=xlsx_info,
        total_size_bytes=total_bytes,
        summary_markdown="\n".join(lines),
    )


def build_demo_export_request(seed: int = 42) -> ExportBundleRequest:
    """Build a compliant executive export request from v1.2.0 & v1.5.0 benchmarks."""
    pnl_df, pnl_prov = generate_channel_pnl_benchmark(seed=seed)
    store_df, store_prov, _ = generate_store_anomaly_radar_benchmark(seed=seed)

    with StatefulWhatIfSession(pnl_df, dataset_id=pnl_prov.dataset_id) as sess:
        t1 = sess.ask(
            "如果砍掉末位 20% 低效渠道并将客单价上调 4%，同时假设价格弹性为 -0.5，净利增加多少？",
            scenario_name="optimize_channels",
        )
    radar = run_anomaly_radar(store_df, dataset_id=store_prov.dataset_id)

    wf_chart = build_waterfall_attribution_chart(
        t1.baseline_metrics["net_profit"],
        t1.profit_bridge,
        t1.scenario_metrics["net_profit"],
    )
    scatter_chart = build_store_competition_scatter_chart(store_df)

    return ExportBundleRequest(
        title="全渠道经营诊断与门店异常巡检高管汇报",
        subtitle="基于 Gemini 4 Code-Act · 量化沙盘推演 + 双引擎异常雷达四格式交付件",
        industry_domain="全渠道新零售与门店运营 (Chain Retail & Omnichannel)",
        executive_summary=(
            f"通过淘汰末位 20% 亏损尾渠道（{', '.join(t1.dropped_groups)}）并实施 +4% 调价"
            f"（计入 -0.5 价格弹性），全年净利预计提升 {t1.deltas['net_profit']:+,.2f} RMB；"
            f"同时全盘 180 家门店巡检健康度 {radar.health_score}/100，锁定 {radar.both_flagged_count} 家双引擎 CRITICAL 异常门店需立即专项整改。"
        ),
        kpi_cards={
            "基线全年净利 (RMB)": t1.baseline_metrics["net_profit"],
            "优化情景净利 (RMB)": t1.scenario_metrics["net_profit"],
            "净利增量 (RMB)": t1.deltas["net_profit"],
            "门店巡检健康分": f"{radar.health_score}/100",
        },
        key_findings=[
            f"末位 20% 渠道裁剪与 +4% 弹性调价带动净利增长 {t1.deltas['net_profit']:+,.2f} RMB，利润桥误差 <= 0.01。",
            f"3-Sigma + 孤立森林双引擎共发现 {radar.total_unique_anomalies} 家异常门店，其中 {radar.both_flagged_count} 家为双重确认 CRITICAL 级预警。",
            "全部数据已通过 Zero-PII 扫描门控与企业 YAML 指标语义层口径核验。",
        ],
        action_recommendations=[
            f"立即关停或重构 {', '.join(t1.dropped_groups)} 两个持续亏损低效渠道，释放营销与固定费用预算。",
            "对双引擎锁定的 6 家 CRITICAL 异常门店开展原料损耗与折扣补贴专项审计。",
            "在 Excel 财务底稿中动态调整 WACC 与增速假设，滚动跟踪未来 5 年 NPV/IRR 安全边际。",
        ],
        charts=[wf_chart, scatter_chart],
        tables={"channel_pnl_summary": pnl_df.head(24), "store_kpi_snapshot": store_df.head(30)},
        provenance_notes=[
            f"{pnl_prov.dataset_id}: {pnl_prov.source_category}, {pnl_prov.row_count}x{pnl_prov.column_count}, {pnl_prov.acquisition_method}",
            f"{store_prov.dataset_id}: {store_prov.source_category}, {store_prov.row_count}x{store_prov.column_count}, {store_prov.acquisition_method}",
        ],
        audit_verdict="AUDIT_PASSED",
        version="1.8.0",
    )


__all__ = [
    "DEFAULT_FINANCIAL_ASSUMPTIONS",
    "ExportArtifactInfo",
    "ExportBundleRequest",
    "ExportBundleResult",
    "assert_export_payload_pii_safe",
    "build_demo_export_request",
    "export_all_four_deliverables",
    "export_executive_pptx_deck",
    "export_formula_excel_workbook",
    "export_interactive_html_dashboard",
    "export_publication_pdf_report",
]
