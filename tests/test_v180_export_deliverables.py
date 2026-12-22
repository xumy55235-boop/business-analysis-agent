"""Automated tests for v1.8.0: 4-Format Office Deliverables Export (HTML/PDF/PPTX/Excel)."""

from pathlib import Path

import openpyxl
import pandas as pd
import pypdf
import pytest
from pptx import Presentation

from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.export.deliverables import (
    ExportBundleRequest,
    build_demo_export_request,
    export_all_four_deliverables,
    export_executive_pptx_deck,
    export_formula_excel_workbook,
    export_interactive_html_dashboard,
    export_publication_pdf_report,
)


def test_tc_exp_052_interactive_single_file_html_dashboard(tmp_path: Path) -> None:
    """TC-EXP-052: Verify offline single-file HTML dashboard embeds Plotly, KPIs & provenance."""
    req = build_demo_export_request(seed=42)
    out_html = tmp_path / "dashboard.html"
    info = export_interactive_html_dashboard(req, out_html, offline_plotlyjs=True)

    assert info.format_name == "html"
    assert out_html.exists() and info.size_bytes > 500_000  # includes offline plotly.js
    text = out_html.read_text(encoding="utf-8")
    assert req.title in text
    assert "AUDIT_PASSED" in text
    assert "Zero-PII" in text
    assert "Plotly" in text
    assert "data-table" in text


def test_tc_exp_053_publication_pdf_via_playwright_chromium(tmp_path: Path) -> None:
    """TC-EXP-053: Verify HD PDF consulting report rendered by D-drive Playwright Chromium."""
    req = build_demo_export_request(seed=42)
    out_pdf = tmp_path / "consulting_report.pdf"
    info = export_publication_pdf_report(req, out_pdf)

    assert info.format_name == "pdf"
    assert out_pdf.exists() and info.size_bytes > 10_000
    assert out_pdf.read_bytes().startswith(b"%PDF-")

    reader = pypdf.PdfReader(str(out_pdf))
    assert len(reader.pages) >= 1
    full_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "AUDIT_PASSED" in full_text or "Executive Summary" in full_text


def test_tc_exp_054_pyramid_executive_pptx_deck(tmp_path: Path) -> None:
    """TC-EXP-054: Verify 16:9 widescreen executive PPTX deck structure and slide content."""
    req = build_demo_export_request(seed=42)
    out_pptx = tmp_path / "executive_deck.pptx"
    info = export_executive_pptx_deck(req, out_pptx)

    assert info.format_name == "pptx"
    assert out_pptx.exists() and info.size_bytes > 20_000
    assert info.metadata["slide_count"] == 6  # Cover + Summary + Findings + 2 Charts + Actions

    prs = Presentation(str(out_pptx))
    assert len(prs.slides) == 6
    assert abs((prs.slide_width / prs.slide_height) - (16.0 / 9.0)) < 0.02

    all_slide_text = "\n".join(
        shape.text
        for slide in prs.slides
        for shape in slide.shapes
        if getattr(shape, "has_text_frame", False)
    )
    assert req.title in all_slide_text
    assert "Executive Summary" in all_slide_text
    assert "Action Plan" in all_slide_text


def test_tc_exp_055_formula_driven_multisheet_excel_workbook(tmp_path: Path) -> None:
    """TC-EXP-055: Verify multi-sheet Excel contains live =SUM, =NPV, =IRR, =IF, =AVERAGE formulas."""
    req = build_demo_export_request(seed=42)
    out_xlsx = tmp_path / "financial_model.xlsx"
    info = export_formula_excel_workbook(req, out_xlsx)

    assert info.format_name == "excel"
    assert out_xlsx.exists() and info.size_bytes > 5_000

    wb = openpyxl.load_workbook(str(out_xlsx), data_only=False)
    assert wb.sheetnames == ["Assumptions_KPI", "DCF_Valuation", "Data_Tables", "Governance_Audit"]

    ws_dcf = wb["DCF_Valuation"]
    dcf_formulas = [
        str(cell.value)
        for row in ws_dcf.iter_rows()
        for cell in row
        if isinstance(cell.value, str) and cell.value.startswith("=")
    ]
    joined_dcf = "\n".join(dcf_formulas)
    assert "=SUM(" in joined_dcf
    assert "=NPV(" in joined_dcf
    assert "=IRR(" in joined_dcf
    assert "=IF(" in joined_dcf

    ws_assump = wb["Assumptions_KPI"]
    assert str(ws_assump["B15"].value).startswith("=DCF_Valuation!")

    ws_data = wb["Data_Tables"]
    data_formulas = [
        str(cell.value)
        for row in ws_data.iter_rows()
        for cell in row
        if isinstance(cell.value, str) and cell.value.startswith("=")
    ]
    assert any(f.startswith("=SUM(") for f in data_formulas)
    assert any(f.startswith("=AVERAGE(") for f in data_formulas)


def test_tc_exp_056_one_click_four_format_bundle_and_zero_pii_gate(tmp_path: Path) -> None:
    """TC-EXP-056: Verify one-click 4-format export bundle & Zero-PII output blocking."""
    req = build_demo_export_request(seed=42)
    bundle = export_all_four_deliverables(req, tmp_path / "bundle_out", file_prefix="q4_exec")
    assert bundle.html is not None and bundle.html.file_path.exists()
    assert bundle.pdf is not None and bundle.pdf.file_path.exists()
    assert bundle.pptx is not None and bundle.pptx.file_path.exists()
    assert bundle.excel is not None and bundle.excel.file_path.exists()
    assert bundle.total_size_bytes > 500_000
    assert "HTML" in bundle.summary_markdown and "EXCEL" in bundle.summary_markdown

    # Zero-PII gate blocks unmasked phone number in narrative text
    bad_text_req = ExportBundleRequest(
        title="违规测试报告",
        subtitle="含明文手机",
        industry_domain="test",
        executive_summary="联系人手机号 13800138000 不得导出。",
        kpi_cards={"营收": 100.0},
        key_findings=["正常结论"],
        action_recommendations=["正常建议"],
    )
    with pytest.raises(PIIComplianceError):
        export_all_four_deliverables(bad_text_req, tmp_path / "blocked_1", include_pdf=False)

    # Zero-PII gate blocks unmasked table column
    bad_tbl_req = ExportBundleRequest(
        title="正常标题",
        subtitle="正常副标题",
        industry_domain="test",
        executive_summary="正常摘要",
        kpi_cards={"营收": 100.0},
        key_findings=["正常结论"],
        action_recommendations=["正常建议"],
        tables={"bad": pd.DataFrame({"email": ["ceo@example.com"], "rev": [100.0]})},
    )
    with pytest.raises(PIIComplianceError):
        export_formula_excel_workbook(bad_tbl_req, tmp_path / "blocked.xlsx")
