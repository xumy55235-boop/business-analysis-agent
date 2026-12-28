"""Automated tests for v3.2.0:
Gemini 4 Multimodal Vision Financial Filing OCR + Python Sandbox Cross-Verification
and Voice BI Query Transcription + Executive WAV Audio Briefing Synthesis.
"""

from __future__ import annotations

import io
import os
import subprocess
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ba_agent import __version__
from ba_agent.compliance.privacy_guard import PIIComplianceError
from ba_agent.desktop.app_host import DesktopAppConfig, EmbeddedFastAPIServer
from ba_agent.multimodal.vision_voice import (
    extract_table_from_filing_image,
    generate_synthetic_filing_chart_image,
    generate_synthetic_voice_query_wav,
    normalize_bi_voice_transcript,
    synthesize_executive_voice_briefing,
    transcribe_voice_bi_query,
)
from ba_agent.server.api import create_app

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FLUTTER_APP_DIR = PROJECT_ROOT / "flutter_app"
DART_BAT = Path(r"D:\dev\flutter\bin\dart.bat")


def _flutter_env_v320() -> dict[str, str]:
    env = os.environ.copy()
    env["PUB_CACHE"] = r"D:\dev\flutter\.pub-cache"
    return env


def test_tc_mm_079_vision_filing_ocr_sandbox_verification_and_pii_block() -> None:
    """TC-MM-079: Vision OCR extracts 5-quarter filing PNG, verifies math in sandbox, and blocks PII screenshots."""
    png_bytes, gt_df, prov = generate_synthetic_filing_chart_image()
    assert prov.pii_scan_passed is True
    assert png_bytes.startswith(b"\x89PNG")

    res = extract_table_from_filing_image(png_bytes, dataset_id="SYNTH_FILING_SCREENSHOT_V32")
    assert res.zero_pii_passed is True
    assert res.image_format == "PNG"
    assert res.image_width == 960 and res.image_height == 560
    assert len(res.extracted_df) == len(gt_df) == 5

    # Verify Python sandbox numeric cross-check closure (2025Q3=7200 -> 2026Q3=9648 => +34.0% YoY)
    m = res.sandbox_verified_metrics
    assert m["accounting_closed"] is True
    assert m["total_revenue_mn"] == 41598.0
    assert m["total_operating_profit_mn"] == 6978.59
    assert m["yoy_revenue_growth_pct"] == 34.0
    assert "SANDBOX_VERIFIED_ROWS=5" in res.sandbox_stdout

    # Adversarial screenshot with plaintext phone column must be hard-blocked by Zero-PII gate
    pii_png, _, pii_prov = generate_synthetic_filing_chart_image(include_pii_leak=True)
    assert pii_prov.pii_scan_passed is False
    with pytest.raises(PIIComplianceError):
        extract_table_from_filing_image(pii_png, dataset_id="dirty_screenshot")


def test_tc_mm_080_voice_bi_query_transcription_and_executive_wav_briefing() -> None:
    """TC-MM-080: Voice BI WAV transcription normalizes terms & synthesizes valid playable RIFF WAV briefing."""
    raw_spoken = "请分析各门店毛鸡MV与净罗阿斯，并用沃特伊夫测算加权资本成本变化"
    wav_in = generate_synthetic_voice_query_wav(raw_spoken)
    assert wav_in.startswith(b"RIFF") and wav_in[8:12] == b"WAVE"

    t_res = transcribe_voice_bi_query(wav_in, mime_type="audio/wav")
    assert t_res.zero_pii_passed is True
    assert t_res.detected_language == "zh-CN"
    assert t_res.duration_seconds >= 1.0
    assert "毛GMV" in t_res.normalized_bi_question
    assert "净实收ROAS" in t_res.normalized_bi_question
    assert "What-If" in t_res.normalized_bi_question
    assert "WACC" in t_res.normalized_bi_question
    assert normalize_bi_voice_transcript("萨里麦克斯预测") == "SARIMAX预测"

    # PII spoken in voice query must be blocked
    with pytest.raises(PIIComplianceError):
        transcribe_voice_bi_query(transcript_hint="查询客户手机号13800138000的订单")

    # Synthesize executive voice briefing WAV & inspect genuine PCM RIFF headers
    briefing = synthesize_executive_voice_briefing(
        title="2026Q3 连锁门店异常巡检与利润桥简报",
        metrics={"store_health_score": 93.67, "critical_stores": 6, "what_if_delta_profit": 373144.26},
        summary_text="锁定6家双引擎倒挂异常门店，淘汰末位20%渠道可增厚净利37.3万元。",
    )
    assert briefing.zero_pii_passed is True
    assert briefing.wav_bytes.startswith(b"RIFF") and briefing.wav_bytes[8:12] == b"WAVE"
    assert briefing.size_bytes > 20_000
    assert len(briefing.sha256) == 64
    with wave.open(io.BytesIO(briefing.wav_bytes), "rb") as wf:
        assert wf.getnchannels() == 1
        assert wf.getsampwidth() == 2
        assert wf.getframerate() == 24000
        assert wf.getnframes() > 24000


def test_tc_mm_081_fastapi_multimodal_endpoints_and_live_dart_voice_vision_e2e(tmp_path: Path) -> None:
    """TC-MM-081: Verify FastAPI /vision/extract, /voice/query, /voice/briefing, UI controls & live Dart probe."""
    app = create_app(workspace_dir=tmp_path / "ws_mm_api", api_version=__version__)
    client = TestClient(app)

    # Health & UI surface multimodal v3.2.0 controls
    h = client.get("/api/v1/health").json()
    assert h["multimodal_vision_ready"] is True
    assert h["voice_bi_ready"] is True
    assert h["gemini_models"]["transcribe"] == "gemini-transcribe-1"
    assert h["gemini_models"]["tts"] == "gemini-3.8-flash-tts"

    html_ui = client.get("/").text
    assert 'id="btn-vision-ocr"' in html_ui
    assert 'id="btn-voice-query"' in html_ui
    assert 'id="btn-voice-briefing"' in html_ui
    assert 'id="voice-briefing-player"' in html_ui

    sid = client.post("/api/v1/sessions", json={"title": "多模态语音端到端会话"}).json()["session_id"]

    # 1. Clean PNG screenshot -> HTTP 200 & saved to SQLite workspace
    clean_png, _, _ = generate_synthetic_filing_chart_image()
    v_ok = client.post(
        f"/api/v1/sessions/{sid}/vision/extract",
        files={"file": ("q3_filing.png", clean_png, "image/png")},
        data={"save_to_session": "true"},
    )
    assert v_ok.status_code == 200
    v_data = v_ok.json()
    assert v_data["zero_pii_passed"] is True
    assert v_data["sandbox_verified_metrics"]["yoy_revenue_growth_pct"] == 34.0
    assert v_data["saved_table"]["row_count"] == 5

    # 2. PII-leaking screenshot -> HTTP 422 PII_DETECTED
    dirty_png, _, _ = generate_synthetic_filing_chart_image(include_pii_leak=True)
    v_blk = client.post(
        f"/api/v1/sessions/{sid}/vision/extract",
        files={"file": ("dirty.png", dirty_png, "image/png")},
    )
    assert v_blk.status_code == 422
    assert v_blk.json()["error_code"] == "PII_DETECTED"

    # 3. Voice WAV query -> BI term normalization + analysis execution on store radar session
    voice_sid = client.post("/api/v1/sessions", json={"title": "语音巡检会话"}).json()["session_id"]
    client.post(f"/api/v1/sessions/{voice_sid}/load-demo", json={"demo_id": "store_anomaly_radar"})
    wav_q = generate_synthetic_voice_query_wav("使用3-Sigma与孤立森林异常雷达巡检门店毛鸡MV并分析净罗阿斯")
    vq_resp = client.post(
        f"/api/v1/sessions/{voice_sid}/voice/query",
        files={"file": ("query.wav", wav_q, "audio/wav")},
        data={"run_analysis": "true"},
    )
    assert vq_resp.status_code == 200
    vq_data = vq_resp.json()
    assert "毛GMV" in vq_data["normalized_bi_question"]
    assert "净实收ROAS" in vq_data["normalized_bi_question"]
    assert vq_data["analysis_summary"]["audit_verdict"] == "AUDIT_PASSED"

    # 4. Executive voice briefing WAV -> downloadable with audio/wav MIME + RIFF/WAVE bytes
    vb_resp = client.post(f"/api/v1/sessions/{sid}/voice/briefing", json={"voice": "Kore"})
    assert vb_resp.status_code == 200
    vb_data = vb_resp.json()
    dl_resp = client.get(vb_data["download_url"])
    assert dl_resp.status_code == 200
    assert "audio/wav" in dl_resp.headers["content-type"]
    assert dl_resp.content.startswith(b"RIFF") and dl_resp.content[8:12] == b"WAVE"

    # 5. Live cross-runtime Dart <-> Python multimodal Vision + Voice WAV download verification
    png_file = tmp_path / "filing_chart.png"
    png_file.write_bytes(clean_png)
    dart_dl = tmp_path / "dart_wav_dl"
    cfg = DesktopAppConfig(port=0, workspace_dir=tmp_path / "ws_dart_mm", api_version=__version__)
    with EmbeddedFastAPIServer(cfg) as srv:
        proc = subprocess.run(
            ["cmd", "/c", str(DART_BAT), "run", "bin/multimodal_voice_probe.dart", srv.base_url, str(png_file), str(dart_dl)],
            cwd=FLUTTER_APP_DIR,
            env=_flutter_env_v320(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
            check=False,
        )
        assert proc.returncode == 0, f"Dart multimodal probe failed:\n{proc.stdout}\n{proc.stderr}"
        assert "[DART_MULTIMODAL_OK]" in proc.stdout
        assert "vision_rows=5" in proc.stdout
        assert "yoy_growth=34.0" in proc.stdout
        assert "riff_wave=true sha256_ok=true" in proc.stdout
