"""Morphology A Core UI: Three-Pane Modern Dual-Theme Business Analysis Workbench (v2.2.0).

Served directly by FastAPI at `/` and `/workbench` with 100% offline local Plotly.js
(`/api/v1/assets/plotly.min.js`), dark/light executive theme toggle, left governance
sidebar (sessions, 5-industry one-click demos, semantic metric dictionary, Gemini 4
model panel), center transparent Code-Act SSE stream + drag-and-drop PII interception
& one-click SHA-256 redaction modal, and right interactive Plotly canvas + hygiene
reconciliation + report preview + 4-format one-click export bar.
"""

from __future__ import annotations

import html as html_lib


def render_workbench_html(*, api_version: str = "3.4.0") -> str:
    """Render the self-contained Three-Pane Morphology A Web Workbench HTML."""
    ver = html_lib.escape(api_version)
    return f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>BA-Agent Studio ({ver}) — 综合性商业分析智能体工作台</title>
  <script src="/api/v1/assets/plotly.min.js"></script>
  <style>
    :root {{
      --bg-app: #F1F5F9;
      --bg-surface: #FFFFFF;
      --bg-muted: #F8FAFC;
      --bg-code: #0F172A;
      --text-primary: #0F172A;
      --text-secondary: #475569;
      --text-muted: #64748B;
      --border: #E2E8F0;
      --accent: #1E3A8A;
      --accent-2: #0EA5E9;
      --emerald: #10B981;
      --amber: #F59E0B;
      --coral: #EF4444;
      --shadow: 0 4px 16px rgba(15, 23, 42, 0.06);
    }}
    html[data-theme="dark"] {{
      --bg-app: #0B1120;
      --bg-surface: #111827;
      --bg-muted: #1E293B;
      --bg-code: #020617;
      --text-primary: #F8FAFC;
      --text-secondary: #CBD5E1;
      --text-muted: #94A3B8;
      --border: #334155;
      --accent: #38BDF8;
      --accent-2: #6366F1;
      --shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0; height: 100%; overflow: hidden;
      font-family: "Microsoft YaHei", "PingFang SC", "Inter", system-ui, sans-serif;
      background: var(--bg-app); color: var(--text-primary);
    }}
    .app-shell {{ display: flex; flex-direction: column; height: 100vh; }}
    .topbar {{
      height: 56px; padding: 0 18px; display: flex; align-items: center; justify-content: space-between;
      background: linear-gradient(90deg, #0F172A 0%, #1E3A8A 65%, #0284C7 100%);
      color: #FFFFFF; border-bottom: 1px solid rgba(255,255,255,0.12); flex-shrink: 0;
    }}
    .brand {{ display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 16px; }}
    .brand-pill {{
      font-size: 11px; padding: 3px 9px; border-radius: 999px;
      background: rgba(255,255,255,0.16); border: 1px solid rgba(255,255,255,0.28);
    }}
    .topbar-actions {{ display: flex; align-items: center; gap: 10px; }}
    .shield-pill {{
      font-size: 12px; padding: 4px 10px; border-radius: 999px;
      background: rgba(16, 185, 129, 0.24); border: 1px solid #34D399; color: #ECFDF5;
    }}
    .btn {{
      border: 1px solid var(--border); background: var(--bg-surface); color: var(--text-primary);
      padding: 6px 12px; border-radius: 8px; cursor: pointer; font-size: 12px; font-weight: 600;
      transition: all 0.15s ease;
    }}
    .btn:hover {{ opacity: 0.92; transform: translateY(-1px); }}
    .btn-primary {{ background: var(--accent); color: #FFFFFF; border-color: transparent; }}
    .btn-emerald {{ background: var(--emerald); color: #FFFFFF; border-color: transparent; }}
    .btn-danger {{ background: var(--coral); color: #FFFFFF; border-color: transparent; }}
    .btn-ghost {{
      background: rgba(255,255,255,0.14); color: #FFFFFF; border-color: rgba(255,255,255,0.25);
    }}

    /* Three-Pane Layout */
    .workspace {{
      display: grid; grid-template-columns: 290px 1fr 440px; flex: 1; min-height: 0; overflow: hidden;
    }}
    .pane {{
      display: flex; flex-direction: column; min-height: 0; overflow: hidden;
      border-right: 1px solid var(--border); background: var(--bg-surface);
    }}
    .pane:last-child {{ border-right: none; }}
    .pane-scroll {{ flex: 1; overflow-y: auto; padding: 14px; }}
    .section-title {{
      font-size: 11px; text-transform: uppercase; letter-spacing: 0.06em;
      color: var(--text-muted); margin: 14px 0 8px 0; font-weight: 700;
      display: flex; align-items: center; justify-content: space-between;
    }}
    .section-title:first-child {{ margin-top: 2px; }}

    /* Left Pane Cards */
    .list-item {{
      padding: 9px 11px; border-radius: 9px; border: 1px solid var(--border);
      background: var(--bg-muted); margin-bottom: 7px; cursor: pointer; font-size: 12px;
      transition: border-color 0.15s ease;
    }}
    .list-item:hover, .list-item.active {{ border-color: var(--accent-2); }}
    .list-item.active {{ background: rgba(14, 165, 233, 0.10); }}
    .list-item .sub {{ font-size: 11px; color: var(--text-muted); margin-top: 3px; }}
    .search-input {{
      width: 100%; padding: 7px 10px; border-radius: 8px; border: 1px solid var(--border);
      background: var(--bg-muted); color: var(--text-primary); font-size: 12px; margin-bottom: 8px;
    }}
    .metric-chip {{
      padding: 7px 9px; border-radius: 8px; background: var(--bg-muted);
      border: 1px solid var(--border); margin-bottom: 6px; font-size: 11px;
    }}
    .metric-chip code {{ color: var(--accent-2); font-weight: 600; }}
    .model-box {{
      padding: 10px; border-radius: 9px; background: var(--bg-muted);
      border: 1px solid var(--border); font-size: 11px; line-height: 1.6;
    }}

    /* Center Pane: Upload + Chat Stream */
    .pane-center {{ background: var(--bg-app); }}
    .upload-bar {{
      padding: 12px 16px; background: var(--bg-surface); border-bottom: 1px solid var(--border);
    }}
    .dropzone {{
      border: 1.5px dashed var(--accent-2); border-radius: 10px; padding: 10px 14px;
      background: var(--bg-muted); display: flex; align-items: center; justify-content: space-between;
      gap: 12px; cursor: pointer; font-size: 12px;
    }}
    .dropzone.dragover {{ background: rgba(14, 165, 233, 0.14); }}
    .table-pills {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }}
    .table-pill {{
      font-size: 11px; padding: 3px 9px; border-radius: 999px;
      background: rgba(30, 58, 138, 0.10); color: var(--accent); border: 1px solid var(--border);
    }}
    .table-pill.redacted {{
      background: rgba(16, 185, 129, 0.14); color: var(--emerald); border-color: var(--emerald);
    }}
    .chat-feed {{ flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 12px; }}
    .msg-card {{
      border-radius: 12px; padding: 13px 15px; box-shadow: var(--shadow);
      background: var(--bg-surface); border: 1px solid var(--border); font-size: 13px; line-height: 1.65;
    }}
    .msg-card.user {{
      align-self: flex-end; max-width: 84%;
      background: linear-gradient(135deg, #1E3A8A, #0284C7); color: #FFFFFF; border: none;
    }}
    .msg-card.agent {{ align-self: stretch; }}
    .stage-pill {{
      display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 6px;
      margin-bottom: 6px; background: rgba(14, 165, 233, 0.14); color: var(--accent-2);
    }}
    .stage-pill.pass {{ background: rgba(16, 185, 129, 0.16); color: var(--emerald); }}
    .code-details {{ margin: 8px 0; }}
    .code-details summary {{ cursor: pointer; font-size: 12px; font-weight: 600; color: var(--accent-2); }}
    pre.code-block {{
      background: var(--bg-code); color: #E2E8F0; padding: 10px 12px; border-radius: 8px;
      overflow-x: auto; font-size: 11.5px; line-height: 1.5; margin: 6px 0 0 0;
    }}
    .composer {{
      padding: 12px 16px; background: var(--bg-surface); border-top: 1px solid var(--border);
      display: flex; gap: 10px; align-items: flex-end;
    }}
    .composer textarea {{
      flex: 1; resize: none; height: 48px; padding: 10px 12px; border-radius: 10px;
      border: 1px solid var(--border); background: var(--bg-muted); color: var(--text-primary);
      font-family: inherit; font-size: 13px;
    }}

    /* Right Pane: Tabs, Plotly Canvas, What-If Sliders, Pinboard, Export Bar */
    .workspace {{
      display: grid; grid-template-columns: 280px 1fr 480px; flex: 1; min-height: 0; overflow: hidden;
    }}
    .tabs {{
      display: flex; flex-wrap: wrap; border-bottom: 1px solid var(--border); background: var(--bg-muted); padding: 0 8px;
    }}
    .tab-btn {{
      padding: 9px 10px; font-size: 11.5px; font-weight: 700; border: none; background: transparent;
      color: var(--text-muted); cursor: pointer; border-bottom: 2.5px solid transparent;
    }}
    .tab-btn.active {{ color: var(--accent); border-bottom-color: var(--accent-2); }}
    .tab-badge {{
      display: inline-block; margin-left: 4px; padding: 1px 6px; border-radius: 999px;
      font-size: 10px; background: var(--accent-2); color: #FFFFFF;
    }}
    .slider-panel {{
      background: var(--bg-muted); border: 1px solid var(--border); border-radius: 10px;
      padding: 12px; margin-bottom: 12px;
    }}
    .slider-row {{
      display: grid; grid-template-columns: 128px 1fr 56px; align-items: center; gap: 8px;
      margin-bottom: 8px; font-size: 11.5px;
    }}
    .slider-row input[type="range"] {{ width: 100%; accent-color: var(--accent-2); cursor: pointer; }}
    .slider-val {{ text-align: right; font-weight: 700; color: var(--accent); }}
    .chart-header {{
      display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px;
    }}
    .btn-xs {{ padding: 3px 8px; font-size: 11px; border-radius: 6px; }}
    .pinboard-grid {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
    .tab-panel {{ display: none; }}
    .tab-panel.active {{ display: block; }}
    .chart-card {{
      background: var(--bg-muted); border: 1px solid var(--border); border-radius: 10px;
      padding: 10px; margin-bottom: 12px;
    }}
    .plotly-host {{ width: 100%; min-height: 320px; }}
    .kpi-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }}
    .kpi-tile {{
      padding: 10px; border-radius: 9px; background: var(--bg-muted); border: 1px solid var(--border);
    }}
    .kpi-tile .lbl {{ font-size: 11px; color: var(--text-muted); }}
    .kpi-tile .val {{ font-size: 16px; font-weight: 700; color: var(--accent); margin-top: 4px; }}
    table.mini-table {{ width: 100%; border-collapse: collapse; font-size: 11.5px; }}
    table.mini-table th, table.mini-table td {{
      padding: 6px 8px; border-bottom: 1px solid var(--border); text-align: left;
    }}
    .export-bar {{
      padding: 11px 14px; border-top: 1px solid var(--border); background: var(--bg-muted);
      display: flex; flex-direction: column; gap: 8px;
    }}
    .export-links {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .export-link {{
      text-decoration: none; font-size: 11.5px; font-weight: 600; padding: 5px 9px;
      border-radius: 7px; background: var(--bg-surface); border: 1px solid var(--accent-2);
      color: var(--accent);
    }}

    /* PII Interception Modal */
    .modal-backdrop {{
      position: fixed; inset: 0; background: rgba(15, 23, 42, 0.62);
      display: none; align-items: center; justify-content: center; z-index: 999;
    }}
    .modal-backdrop.open {{ display: flex; }}
    .modal-card {{
      width: 560px; max-width: 92vw; background: var(--bg-surface); color: var(--text-primary);
      border-radius: 14px; padding: 20px 22px; border: 1px solid var(--coral);
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35);
    }}
    .modal-card h3 {{ margin: 0 0 8px 0; color: var(--coral); }}
    .finding-row {{
      padding: 8px 10px; border-radius: 8px; background: var(--bg-muted);
      border: 1px solid var(--border); margin-bottom: 6px; font-size: 12px;
    }}
    .modal-actions {{ display: flex; justify-content: flex-end; gap: 10px; margin-top: 14px; }}
    .report-pre {{ white-space: pre-wrap; font-size: 12.5px; line-height: 1.65; }}
  </style>
</head>
<body>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand">
        <span>BA-Agent Studio</span>
        <span class="brand-pill">{ver} · 形态 A 工作台</span>
        <span id="active-session-badge" class="brand-pill">初始化中...</span>
      </div>
      <div class="topbar-actions">
        <span class="shield-pill">Zero-PII 门控在线</span>
        <button id="btn-theme-toggle" class="btn btn-ghost" type="button">切换深色主题</button>
        <button id="btn-new-session" class="btn btn-emerald" type="button">+ 新建会话</button>
      </div>
    </header>

    <main class="workspace">
      <!-- Left Pane: Sessions, Demos, Metric Dictionary, Gemini 4 Models -->
      <aside id="pane-left" class="pane">
        <div class="pane-scroll">
          <div class="section-title">
            <span>工作区会话 (SQLite)</span>
            <span id="session-count">0</span>
          </div>
          <div id="sessions-list"></div>

          <div class="section-title">
            <span>五大行业一键演示舱</span>
            <span id="demo-count">0</span>
          </div>
          <div id="demos-list"></div>

          <div class="section-title">
            <span>企业标准指标口径词典</span>
            <span id="metric-count">0</span>
          </div>
          <input id="metric-search" class="search-input" type="text" placeholder="搜索指标 (如 净ROAS / 毛GMV / NDR)..." />
          <div id="metrics-list"></div>

          <div class="section-title"><span>Gemini 4 模型与密钥面板</span></div>
          <div id="model-panel" class="model-box">加载模型配置中...</div>
        </div>
      </aside>

      <!-- Center Pane: Upload + PII Gate + Transparent Code-Act Stream -->
      <section id="pane-center" class="pane pane-center">
        <div class="upload-bar">
          <div id="dropzone" class="dropzone">
            <div>
              <strong>多表拖拽上传（CSV / XLSX / Parquet / JSON）</strong>
              <div style="font-size:11px;color:var(--text-muted)">自动触发 Zero-PII 隐私扫描；检测到明文隐私立即拦截并弹出本地一键 SHA-256 脱敏窗</div>
            </div>
            <button id="btn-pick-file" class="btn btn-primary" type="button">选择文件</button>
            <input id="file-input" type="file" accept=".csv,.xlsx,.xls,.parquet,.json" style="display:none" />
          </div>
          <div id="table-pills" class="table-pills"></div>
        </div>

        <div id="chat-feed" class="chat-feed">
          <div class="msg-card agent">
            <span class="stage-pill pass">SYSTEM READY</span>
            <div>欢迎使用 <strong>综合性商业分析智能体（形态 A · {ver}）</strong>。点击左侧任意行业演示舱或上传本地表格，即可开启透明 Code-Act 代码流分析与实时图表推演。</div>
          </div>
        </div>

        <div style="display:flex;gap:8px;padding:6px 14px 0 14px;flex-wrap:wrap;align-items:center;background:var(--bg-surface);border-top:1px solid var(--border);">
          <button id="btn-vision-ocr" class="btn btn-xs" type="button">📷 财报截图识读 (Vision OCR)</button>
          <input id="vision-file-input" type="file" accept="image/png,image/jpeg,image/webp" style="display:none" />
          <button id="btn-voice-query" class="btn btn-xs" type="button">🎙️ 语音商业提问</button>
          <button id="btn-voice-briefing" class="btn btn-xs" type="button">🔊 高管音频简报 (TTS WAV)</button>
          <div id="voice-briefing-bar" style="display:none;align-items:center;gap:8px;font-size:11.5px;">
            <audio id="voice-briefing-player" controls style="height:28px;"></audio>
            <a id="voice-briefing-dl" class="btn btn-xs" download>下载 WAV</a>
          </div>
        </div>
        <div class="composer">
          <textarea id="question-input" placeholder="输入商业分析问题（如：使用3-Sigma与孤立森林异常雷达巡检全量门店KPI，并生成门店竞争散点图）..."></textarea>
          <button id="btn-send" class="btn btn-primary" type="button" style="height:48px;padding:0 20px;">发送分析</button>
        </div>
      </section>

      <!-- Right Pane: Plotly Canvas, What-If Sliders, Executive Pinboard, Hygiene & Export -->
      <aside id="pane-right" class="pane">
        <div class="tabs">
          <button class="tab-btn active" data-tab="charts" type="button">图表画布</button>
          <button class="tab-btn" data-tab="whatif" type="button">What-If 沙盘</button>
          <button class="tab-btn" data-tab="pinboard" type="button">高管大屏 <span id="pin-count" class="tab-badge">0</span></button>
          <button class="tab-btn" data-tab="metrics" type="button">清洗对账</button>
          <button class="tab-btn" data-tab="report" type="button">报告预览</button>
        </div>
        <div class="pane-scroll">
          <div id="tab-charts" class="tab-panel active">
            <div id="charts-container" style="font-size:12px;color:var(--text-muted)">运行分析后，此处将实时渲染高管级交互式 Plotly 图表，并可一键固定至高管大屏。</div>
          </div>
          <div id="tab-whatif" class="tab-panel">
            <div class="slider-panel">
              <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
                <strong style="font-size:12.5px;">交互式经营杠杆与估值沙盘</strong>
                <div style="display:flex;gap:6px;">
                  <button id="btn-reset-whatif" class="btn btn-xs" type="button">重置</button>
                  <button id="btn-run-whatif" class="btn btn-primary btn-xs" type="button">重算沙盘</button>
                </div>
              </div>
              <div class="slider-row">
                <label for="slider-asp">客单价 (ASP)</label>
                <input id="slider-asp" type="range" min="-20" max="25" step="1" value="4" />
                <span id="val-asp" class="slider-val">+4%</span>
              </div>
              <div class="slider-row">
                <label for="slider-volume">销量 / 杯量</label>
                <input id="slider-volume" type="range" min="-25" max="30" step="1" value="0" />
                <span id="val-volume" class="slider-val">0%</span>
              </div>
              <div class="slider-row">
                <label for="slider-drop">淘汰末位渠道</label>
                <input id="slider-drop" type="range" min="0" max="40" step="10" value="20" />
                <span id="val-drop" class="slider-val">20%</span>
              </div>
              <div class="slider-row">
                <label for="slider-return">退货率变化</label>
                <input id="slider-return" type="range" min="-8" max="8" step="1" value="0" />
                <span id="val-return" class="slider-val">0pp</span>
              </div>
              <div class="slider-row">
                <label for="slider-marketing">营销投流费</label>
                <input id="slider-marketing" type="range" min="-40" max="40" step="5" value="0" />
                <span id="val-marketing" class="slider-val">0%</span>
              </div>
              <div class="slider-row">
                <label for="slider-fixed">租金 / 固定成本</label>
                <input id="slider-fixed" type="range" min="-30" max="30" step="2" value="-10" />
                <span id="val-fixed" class="slider-val">-10%</span>
              </div>
              <div class="slider-row">
                <label for="slider-wacc">折现率 WACC</label>
                <input id="slider-wacc" type="range" min="6" max="18" step="0.5" value="10" />
                <span id="val-wacc" class="slider-val">10.0%</span>
              </div>
              <div style="display:flex;align-items:center;justify-content:space-between;font-size:11.5px;margin-top:6px;">
                <label for="select-elasticity">价格弹性联动系数：</label>
                <select id="select-elasticity" class="search-input" style="width:150px;margin:0;padding:4px 6px;">
                  <option value="-0.5" selected>-0.5 (温和弹性)</option>
                  <option value="0">0.0 (无弹性)</option>
                  <option value="-0.8">-0.8 (敏感弹性)</option>
                </select>
              </div>
            </div>
            <div id="whatif-kpi-strip" class="kpi-grid"></div>
            <div class="chart-card">
              <div class="chart-header">
                <strong style="font-size:12px;">利润桥瀑布图 (Profit Bridge)</strong>
                <button id="btn-pin-whatif-wf" class="btn btn-xs" type="button">📌 固定至大屏</button>
              </div>
              <div id="whatif-waterfall-plot" class="plotly-host" style="min-height:280px;"></div>
            </div>
            <div class="chart-card">
              <div class="chart-header">
                <strong style="font-size:12px;">单因素敏感性龙卷风图 (Tornado)</strong>
                <button id="btn-pin-whatif-tor" class="btn btn-xs" type="button">📌 固定至大屏</button>
              </div>
              <div id="whatif-tornado-plot" class="plotly-host" style="min-height:280px;"></div>
            </div>
          </div>
          <div id="tab-pinboard" class="tab-panel">
            <div class="section-title">
              <span>自定义高管经营大屏 (SQLite 持久化)</span>
              <span id="pinboard-status" style="font-size:11px;">支持多轮图表跨会话拼装</span>
            </div>
            <div id="pinboard-grid" class="pinboard-grid">
              <div style="font-size:12px;color:var(--text-muted)">尚未固定图表。点击任意图表右上角的“📌 固定至大屏”即可拼装高管看板。</div>
            </div>
          </div>
          <div id="tab-metrics" class="tab-panel">
            <div class="section-title"><span>实算核心 KPI</span></div>
            <div id="kpi-grid" class="kpi-grid"></div>
            <div class="section-title"><span>数据清洗对账单 (Hygiene Closure)</span></div>
            <table class="mini-table">
              <thead><tr><th>表名</th><th>原始行</th><th>清洗后</th><th>去重/空/负</th></tr></thead>
              <tbody id="hygiene-tbody"></tbody>
            </table>
          </div>
          <div id="tab-report" class="tab-panel">
            <div id="report-preview" class="report-pre">尚无生成的咨询报告。</div>
          </div>
        </div>
        <div class="export-bar">
          <div style="display:flex;align-items:center;justify-content:space-between;">
            <strong style="font-size:12px;">四格式商业交付物一键导出</strong>
            <button id="btn-export-all" class="btn btn-emerald" type="button">一键生成 4 格式交付包</button>
          </div>
          <div id="export-links" class="export-links">
            <span style="font-size:11px;color:var(--text-muted)">支持 HTML 看板 · 高清 PDF · 16:9 PPTX · 动态公式 Excel</span>
          </div>
        </div>
      </aside>
    </main>
  </div>

  <!-- PII Interception & One-Click Local SHA-256 Redaction Modal -->
  <div id="pii-modal" class="modal-backdrop" role="dialog" aria-modal="true">
    <div class="modal-card">
      <h3>Zero-PII 隐私红线拦截预警</h3>
      <p id="pii-modal-msg" style="font-size:12.5px;margin:0 0 10px 0;"></p>
      <div id="pii-findings-list"></div>
      <div class="modal-actions">
        <button id="btn-cancel-redact" class="btn" type="button">取消上传</button>
        <button id="btn-confirm-redact" class="btn btn-emerald" type="button">一键本地 SHA-256 脱敏并入库</button>
      </div>
    </div>
  </div>

  <script>
    const state = {{
      sessionId: null,
      sessions: [],
      demos: [],
      metrics: [],
      pinnedCharts: [],
      lastWhatIfCharts: {{ waterfall: null, tornado: null }},
      pendingPiiFile: null,
      theme: "light",
    }};

    function escapeHtml(str) {{
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function setTheme(nextTheme) {{
      state.theme = nextTheme;
      document.documentElement.setAttribute("data-theme", nextTheme);
      document.getElementById("btn-theme-toggle").textContent =
        nextTheme === "dark" ? "切换浅色主题" : "切换深色主题";
    }}

    document.getElementById("btn-theme-toggle").addEventListener("click", () => {{
      setTheme(state.theme === "dark" ? "light" : "dark");
    }});

    document.querySelectorAll(".tab-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        const tabName = btn.dataset.tab;
        document.getElementById("tab-" + tabName).classList.add("active");
        if (tabName === "whatif" && !state.lastWhatIfCharts.waterfall) {{
          runWhatIfSliders();
        }}
        if (tabName === "pinboard") {{
          renderPinboard();
        }}
      }});
    }});

    async function loadBootstrap() {{
      const [hRes, dRes, mRes, cfgRes, sRes] = await Promise.all([
        fetch("/api/v1/health"),
        fetch("/api/v1/demos"),
        fetch("/api/v1/metrics/dictionary"),
        fetch("/api/v1/config/models"),
        fetch("/api/v1/sessions"),
      ]);
      const demosData = await dRes.json();
      const metricsData = await mRes.json();
      const cfgData = await cfgRes.json();
      const sessData = await sRes.json();
      await hRes.json();

      state.demos = demosData.demos || [];
      state.metrics = metricsData.metrics || [];
      state.sessions = sessData.sessions || [];

      renderDemos();
      renderMetrics("");
      renderModelPanel(cfgData);

      if (state.sessions.length === 0) {{
        await createNewSession("默认商业分析工作区");
      }} else {{
        await selectSession(state.sessions[0].session_id);
      }}
    }}

    function renderModelPanel(cfg) {{
      const el = document.getElementById("model-panel");
      el.innerHTML =
        `<div><strong>Planner:</strong> ${{escapeHtml(cfg.planner_model)}}</div>` +
        `<div><strong>Coder:</strong> ${{escapeHtml(cfg.coder_model)}}</div>` +
        `<div><strong>Fast:</strong> ${{escapeHtml(cfg.fast_model)}}</div>` +
        `<div><strong>API Key 状态:</strong> ${{cfg.gemini_api_key_configured ? "已配置 (Live Gemini 4)" : "离线确定性沙箱模式"}}</div>`;
    }}

    function renderSessions() {{
      document.getElementById("session-count").textContent = String(state.sessions.length);
      const wrap = document.getElementById("sessions-list");
      wrap.innerHTML = "";
      state.sessions.forEach((s) => {{
        const div = document.createElement("div");
        div.className = "list-item" + (s.session_id === state.sessionId ? " active" : "");
        div.innerHTML = `<div><strong>${{escapeHtml(s.title)}}</strong></div><div class="sub">${{escapeHtml(s.session_id)}}</div>`;
        div.onclick = () => selectSession(s.session_id);
        wrap.appendChild(div);
      }});
    }}

    function renderDemos() {{
      document.getElementById("demo-count").textContent = String(state.demos.length);
      const wrap = document.getElementById("demos-list");
      wrap.innerHTML = "";
      state.demos.forEach((d) => {{
        const div = document.createElement("div");
        div.className = "list-item demo-item";
        div.dataset.demoId = d.demo_id;
        div.innerHTML = `<div><strong>${{escapeHtml(d.title)}}</strong></div><div class="sub">${{escapeHtml(d.industry_domain)}}</div>`;
        div.onclick = async () => {{
          if (!state.sessionId) return;
          const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/load-demo`, {{
            method: "POST",
            headers: {{ "Content-Type": "application/json" }},
            body: JSON.stringify({{ demo_id: d.demo_id }}),
          }});
          if (r.ok) {{
            document.getElementById("question-input").value = d.default_question;
            await selectSession(state.sessionId);
          }}
        }};
        wrap.appendChild(div);
      }});
    }}

    function renderMetrics(query) {{
      const q = (query || "").trim().toLowerCase();
      const filtered = state.metrics.filter((m) =>
        !q || m.metric_id.toLowerCase().includes(q) || m.display_name.toLowerCase().includes(q) ||
        (m.aliases || []).some((a) => a.toLowerCase().includes(q))
      );
      document.getElementById("metric-count").textContent = String(filtered.length);
      const wrap = document.getElementById("metrics-list");
      wrap.innerHTML = filtered.slice(0, 8).map((m) =>
        `<div class="metric-chip"><strong>${{escapeHtml(m.display_name)}}</strong> (<code>${{escapeHtml(m.metric_id)}}</code>)<div style="color:var(--text-muted)">${{escapeHtml(m.formula_expr)}} [${{escapeHtml(m.unit)}}]</div></div>`
      ).join("");
    }}

    document.getElementById("metric-search").addEventListener("input", (e) => renderMetrics(e.target.value));

    async function createNewSession(title) {{
      const r = await fetch("/api/v1/sessions", {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ title: title || "新建商业分析会话" }}),
      }});
      const created = await r.json();
      const sRes = await fetch("/api/v1/sessions");
      state.sessions = (await sRes.json()).sessions || [];
      await selectSession(created.session_id);
    }}

    document.getElementById("btn-new-session").addEventListener("click", () => {{
      createNewSession("分析会话 #" + (state.sessions.length + 1));
    }});

    async function selectSession(sid) {{
      state.sessionId = sid;
      const r = await fetch(`/api/v1/sessions/${{sid}}`);
      const sess = await r.json();
      state.pinnedCharts = sess.pinned_charts || [];
      document.getElementById("active-session-badge").textContent = `${{sess.title}} (${{sid}})`;
      document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
      renderSessions();
      renderTablePills(sess.tables || []);
      renderExports(sess.exports || []);
      renderPinboard();
    }}

    async function pinChartToDashboard(chartObj) {{
      if (!state.sessionId || !chartObj) return;
      const cid = (chartObj.chart_id || "chart") + "_" + Date.now();
      const payload = {{
        chart_id: cid,
        chart_type: chartObj.chart_type || "custom",
        title: chartObj.title || "高管看板图表",
        figure_json: chartObj.figure_json,
        insights: chartObj.insights || [],
      }};
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/pinned-charts/add`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify(payload),
      }});
      if (r.ok) {{
        const updated = await r.json();
        state.pinnedCharts = updated.pinned_charts || [];
        document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
        renderPinboard();
      }}
    }}

    async function unpinChartFromDashboard(chartId) {{
      if (!state.sessionId) return;
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/pinned-charts/${{encodeURIComponent(chartId)}}`, {{
        method: "DELETE",
      }});
      if (r.ok) {{
        const updated = await r.json();
        state.pinnedCharts = updated.pinned_charts || [];
        document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
        renderPinboard();
      }}
    }}

    function renderPinboard() {{
      const grid = document.getElementById("pinboard-grid");
      document.getElementById("pin-count").textContent = String(state.pinnedCharts.length);
      if (!state.pinnedCharts.length) {{
        grid.innerHTML = `<div style="font-size:12px;color:var(--text-muted)">尚未固定图表。点击任意图表右上角的“📌 固定至大屏”即可拼装高管看板。</div>`;
        return;
      }}
      grid.innerHTML = "";
      state.pinnedCharts.forEach((ch, idx) => {{
        const card = document.createElement("div");
        card.className = "chart-card pinned-card";
        card.dataset.chartId = ch.chart_id;
        const plotId = "pinned_plot_" + idx + "_" + Date.now();
        card.innerHTML =
          `<div class="chart-header">` +
          `<strong style="font-size:12px;">${{escapeHtml(ch.title)}}</strong>` +
          `<button class="btn btn-xs btn-danger btn-unpin" type="button">移除固定</button>` +
          `</div>` +
          `<div id="${{plotId}}" class="plotly-host" style="min-height:260px;"></div>`;
        card.querySelector(".btn-unpin").onclick = () => unpinChartFromDashboard(ch.chart_id);
        grid.appendChild(card);
        if (window.Plotly && ch.figure_json) {{
          const fig = JSON.parse(ch.figure_json);
          window.Plotly.newPlot(plotId, fig.data || [], fig.layout || {{}}, {{ responsive: true, displayModeBar: false }});
        }}
      }});
    }}

    function updateSliderLabels() {{
      const fmtSigned = (v, suffix) => (Number(v) > 0 ? "+" : "") + v + suffix;
      document.getElementById("val-asp").textContent = fmtSigned(document.getElementById("slider-asp").value, "%");
      document.getElementById("val-volume").textContent = fmtSigned(document.getElementById("slider-volume").value, "%");
      document.getElementById("val-drop").textContent = document.getElementById("slider-drop").value + "%";
      document.getElementById("val-return").textContent = fmtSigned(document.getElementById("slider-return").value, "pp");
      document.getElementById("val-marketing").textContent = fmtSigned(document.getElementById("slider-marketing").value, "%");
      document.getElementById("val-fixed").textContent = fmtSigned(document.getElementById("slider-fixed").value, "%");
      document.getElementById("val-wacc").textContent = Number(document.getElementById("slider-wacc").value).toFixed(1) + "%";
    }}

    let whatIfTimer = null;
    async function runWhatIfSliders() {{
      if (!state.sessionId) return;
      updateSliderLabels();
      const elVal = Number(document.getElementById("select-elasticity").value);
      const payload = {{
        asp_delta_pct: Number(document.getElementById("slider-asp").value),
        volume_delta_pct: Number(document.getElementById("slider-volume").value),
        drop_bottom_n_pct_groups: Number(document.getElementById("slider-drop").value),
        return_rate_delta_pct_pts: Number(document.getElementById("slider-return").value),
        marketing_spend_delta_pct: Number(document.getElementById("slider-marketing").value),
        fixed_cost_delta_pct: Number(document.getElementById("slider-fixed").value),
        wacc_pct: Number(document.getElementById("slider-wacc").value),
        price_elasticity: elVal === 0 ? null : elVal,
      }};
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/what-if`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify(payload),
      }});
      if (!r.ok) return;
      const d = await r.json();
      const dcf = d.dcf_valuation || {{}};
      document.getElementById("whatif-kpi-strip").innerHTML =
        `<div class="kpi-tile"><div class="lbl">情景净利 (RMB)</div><div class="val">${{Number(d.scenario_metrics.net_profit).toLocaleString()}}</div></div>` +
        `<div class="kpi-tile"><div class="lbl">净利增量 Delta</div><div class="val" style="color:${{d.deltas.net_profit >= 0 ? 'var(--emerald)' : 'var(--coral)'}}">${{d.deltas.net_profit >= 0 ? '+' : ''}}${{Number(d.deltas.net_profit).toLocaleString()}}</div></div>` +
        `<div class="kpi-tile"><div class="lbl">DCF 估值 NPV (WACC=${{dcf.wacc_pct}}%)</div><div class="val">${{Number(dcf.npv || 0).toLocaleString()}}</div></div>` +
        `<div class="kpi-tile"><div class="lbl">利润桥闭环 / 决策</div><div class="val" style="font-size:13px;">${{d.profit_bridge_closure_ok ? 'PASS' : 'FAIL'}} · ${{escapeHtml(dcf.decision || '')}}</div></div>`;

      state.lastWhatIfCharts.waterfall = d.waterfall_chart;
      state.lastWhatIfCharts.tornado = d.tornado_chart;
      if (window.Plotly) {{
        const wf = JSON.parse(d.waterfall_chart.figure_json);
        window.Plotly.newPlot("whatif-waterfall-plot", wf.data || [], wf.layout || {{}}, {{ responsive: true, displayModeBar: false }});
        const tor = JSON.parse(d.tornado_chart.figure_json);
        window.Plotly.newPlot("whatif-tornado-plot", tor.data || [], tor.layout || {{}}, {{ responsive: true, displayModeBar: false }});
      }}
    }}

    ["slider-asp", "slider-volume", "slider-drop", "slider-return", "slider-marketing", "slider-fixed", "slider-wacc"].forEach((id) => {{
      const el = document.getElementById(id);
      el.addEventListener("input", () => {{
        updateSliderLabels();
        clearTimeout(whatIfTimer);
        whatIfTimer = setTimeout(runWhatIfSliders, 120);
      }});
      el.addEventListener("change", runWhatIfSliders);
    }});
    document.getElementById("select-elasticity").addEventListener("change", runWhatIfSliders);
    document.getElementById("btn-run-whatif").addEventListener("click", runWhatIfSliders);
    document.getElementById("btn-reset-whatif").addEventListener("click", () => {{
      document.getElementById("slider-asp").value = 0;
      document.getElementById("slider-volume").value = 0;
      document.getElementById("slider-drop").value = 0;
      document.getElementById("slider-return").value = 0;
      document.getElementById("slider-marketing").value = 0;
      document.getElementById("slider-fixed").value = 0;
      document.getElementById("slider-wacc").value = 10;
      runWhatIfSliders();
    }});
    document.getElementById("btn-pin-whatif-wf").addEventListener("click", () => pinChartToDashboard(state.lastWhatIfCharts.waterfall));
    document.getElementById("btn-pin-whatif-tor").addEventListener("click", () => pinChartToDashboard(state.lastWhatIfCharts.tornado));

    function renderTablePills(tables) {{
      const wrap = document.getElementById("table-pills");
      if (!tables.length) {{
        wrap.innerHTML = `<span style="font-size:11px;color:var(--text-muted)">当前会话未加载数据表（点击左侧演示舱或拖拽上传）</span>`;
        return;
      }}
      wrap.innerHTML = tables.map((t) => {{
        const cls = t.pii_redacted ? "table-pill redacted" : "table-pill";
        const tag = t.pii_redacted ? " · SHA-256 已脱敏" : " · Zero-PII";
        return `<span class="${{cls}}">${{escapeHtml(t.table_name)}} (${{t.row_count}}×${{t.column_count}}${{tag}})</span>`;
      }}).join("");
    }}

    function renderExports(exportsList) {{
      const wrap = document.getElementById("export-links");
      if (!exportsList.length) return;
      wrap.innerHTML = exportsList.slice(0, 4).map((e) =>
        `<a class="export-link" href="${{e.download_url}}" target="_blank" download>${{escapeHtml(e.format_name.toUpperCase())}} (${{Math.round(e.size_bytes/1024)}}KB)</a>`
      ).join("");
    }}

    async function uploadFile(file, autoRedact) {{
      if (!state.sessionId || !file) return;
      const fd = new FormData();
      fd.append("file", file);
      fd.append("auto_redact", autoRedact ? "true" : "false");
      const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/tables/upload`, {{
        method: "POST",
        body: fd,
      }});
      const body = await r.json();
      if (r.status === 422 && body.error_code === "PII_DETECTED") {{
        state.pendingPiiFile = file;
        openPiiModal(body.message, body.preview);
        return;
      }}
      if (r.ok) {{
        closePiiModal();
        await selectSession(state.sessionId);
      }}
    }}

    function openPiiModal(msg, preview) {{
      document.getElementById("pii-modal-msg").textContent = msg;
      const list = document.getElementById("pii-findings-list");
      list.innerHTML = (preview.findings || []).map((f) =>
        `<div class="finding-row"><strong>列：${{escapeHtml(f.column)}}</strong> [${{escapeHtml(f.pii_category)}} · ${{f.affected_rows}}行]<br/>脱敏前打码样本：<code>${{escapeHtml(f.sample_masked_before)}}</code> → 脱敏后：<code>${{escapeHtml(f.sample_hashed_after.slice(0, 20))}}...</code></div>`
      ).join("");
      document.getElementById("pii-modal").classList.add("open");
    }}

    function closePiiModal() {{
      document.getElementById("pii-modal").classList.remove("open");
      state.pendingPiiFile = null;
    }}

    document.getElementById("btn-cancel-redact").addEventListener("click", closePiiModal);
    document.getElementById("btn-confirm-redact").addEventListener("click", async () => {{
      if (state.pendingPiiFile) {{
        await uploadFile(state.pendingPiiFile, true);
      }}
    }});

    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("file-input");
    document.getElementById("btn-pick-file").addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", (e) => {{
      if (e.target.files && e.target.files[0]) uploadFile(e.target.files[0], false);
    }});
    dropzone.addEventListener("dragover", (e) => {{ e.preventDefault(); dropzone.classList.add("dragover"); }});
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {{
      e.preventDefault(); dropzone.classList.remove("dragover");
      if (e.dataTransfer.files && e.dataTransfer.files[0]) uploadFile(e.dataTransfer.files[0], false);
    }});

    function appendChatCard(cls, htmlContent) {{
      const feed = document.getElementById("chat-feed");
      const card = document.createElement("div");
      card.className = "msg-card " + cls;
      card.innerHTML = htmlContent;
      feed.appendChild(card);
      feed.scrollTop = feed.scrollHeight;
      return card;
    }}

    function renderPlotlyChart(chartPayload) {{
      const hostWrap = document.getElementById("charts-container");
      if (hostWrap.querySelector(".chart-card") === null) hostWrap.innerHTML = "";
      const card = document.createElement("div");
      card.className = "chart-card";
      const plotId = "plot_" + Date.now() + "_" + Math.floor(Math.random() * 10000);
      const insHtml = (chartPayload.insights || []).map((i) => `<li>${{escapeHtml(i)}}</li>`).join("");
      card.innerHTML =
        `<div class="chart-header">` +
        `<strong style="font-size:12.5px;">${{escapeHtml(chartPayload.title)}}</strong>` +
        `<button class="btn btn-xs btn-pin-chart" type="button">📌 固定至大屏</button>` +
        `</div>` +
        `<div id="${{plotId}}" class="plotly-host"></div>` +
        `<ul style="font-size:11.5px;margin:8px 0 0 18px;color:var(--text-secondary)">${{insHtml}}</ul>`;
      card.querySelector(".btn-pin-chart").onclick = () => pinChartToDashboard(chartPayload);
      hostWrap.appendChild(card);
      if (window.Plotly) {{
        const fig = JSON.parse(chartPayload.figure_json);
        window.Plotly.newPlot(plotId, fig.data || [], fig.layout || {{}}, {{ responsive: true, displayModeBar: true }});
      }}
    }}

    async function sendAnalysisQuestion() {{
      const input = document.getElementById("question-input");
      const question = input.value.trim();
      if (!question || !state.sessionId) return;
      appendChatCard("user", escapeHtml(question));
      const agentCard = appendChatCard("agent", `<span class="stage-pill">STREAMING</span><div class="stream-body">正在启动 Gemini 4 Code-Act 沙箱流式推演...</div>`);
      const bodyEl = agentCard.querySelector(".stream-body");
      bodyEl.innerHTML = "";
      document.getElementById("charts-container").innerHTML = "";
      document.getElementById("hygiene-tbody").innerHTML = "";

      const res = await fetch(`/api/v1/sessions/${{state.sessionId}}/analyze/stream`, {{
        method: "POST",
        headers: {{ "Content-Type": "application/json" }},
        body: JSON.stringify({{ question }}),
      }});
      const reader = res.body.getReader();
      const decoder = new TextDecoder("utf-8");
      let buffer = "";

      while (true) {{
        const {{ value, done }} = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, {{ stream: true }});
        const blocks = buffer.split("\\n\\n");
        buffer = blocks.pop() || "";
        for (const blk of blocks) {{
          const dataLines = blk.split("\\n").filter((l) => l.startsWith("data: ")).map((l) => l.slice(6));
          if (!dataLines.length) continue;
          const frame = JSON.parse(dataLines.join("\\n"));
          handleStreamFrame(frame, agentCard, bodyEl);
        }}
      }}
      await selectSession(state.sessionId);
    }}

    function handleStreamFrame(frame, agentCard, bodyEl) {{
      const d = frame.data || {{}};
      if (frame.event === "plan") {{
        bodyEl.innerHTML += `<div><span class="stage-pill">PLAN · ${{escapeHtml(d.industry_domain)}}</span><ul>${{(d.hypotheses || []).map((h) => `<li>${{escapeHtml(h)}}</li>`).join("")}}</ul></div>`;
      }} else if (frame.event === "hygiene") {{
        const tr = document.createElement("tr");
        tr.innerHTML = `<td>${{escapeHtml(d.table_name)}}</td><td>${{d.raw_rows}}</td><td>${{d.clean_rows}}</td><td>${{d.duplicate_pk_removed}}/${{d.null_critical_removed}}/${{d.negative_anomalies_removed}}</td>`;
        document.getElementById("hygiene-tbody").appendChild(tr);
      }} else if (frame.event === "code") {{
        bodyEl.innerHTML += `<details class="code-details" open><summary>透明执行代码 (Attempt #${{d.attempt}})</summary><pre class="code-block">${{escapeHtml(d.code)}}</pre></details>`;
      }} else if (frame.event === "stdout") {{
        if (d.metrics && Object.keys(d.metrics).length) {{
          document.getElementById("kpi-grid").innerHTML = Object.entries(d.metrics).slice(0, 8).map(([k, v]) =>
            `<div class="kpi-tile"><div class="lbl">${{escapeHtml(k)}}</div><div class="val">${{escapeHtml(v)}}</div></div>`
          ).join("");
        }}
      }} else if (frame.event === "audit") {{
        const pill = agentCard.querySelector(".stage-pill");
        pill.className = "stage-pill pass";
        pill.textContent = "CRITIC · " + d.verdict;
        bodyEl.innerHTML += `<div style="margin-top:6px;"><span class="stage-pill pass">${{escapeHtml(d.verdict)}}</span> <span style="font-size:11.5px;color:var(--text-muted)">已核验 ${{d.metrics_verified || 0}} 项实算指标 · Zero-PII=${{d.zero_pii_passed}}</span></div>`;
      }} else if (frame.event === "chart") {{
        renderPlotlyChart(d);
      }} else if (frame.event === "report") {{
        document.getElementById("report-preview").textContent = d.markdown || "";
        bodyEl.innerHTML += `<div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border);"><pre class="report-pre" style="margin:0">${{escapeHtml((d.markdown || "").slice(0, 600))}}</pre></div>`;
      }}
    }}

    document.getElementById("btn-send").addEventListener("click", sendAnalysisQuestion);
    document.getElementById("question-input").addEventListener("keydown", (e) => {{
      if (e.key === "Enter" && !e.shiftKey) {{ e.preventDefault(); sendAnalysisQuestion(); }}
    }});

    document.getElementById("btn-vision-ocr").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const btn = document.getElementById("btn-vision-ocr");
      btn.disabled = true; btn.textContent = "📷 正在识图与沙箱复算...";
      try {{
        const fd = new FormData();
        fd.append("use_demo_screenshot", "true");
        fd.append("save_to_session", "true");
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/vision/extract`, {{ method: "POST", body: fd }});
        const data = await r.json();
        if (!r.ok) {{
          appendChatCard("agent", `<span class="stage-pill" style="background:rgba(239,68,68,0.18);color:var(--coral)">VISION BLOCKED</span><div>${{escapeHtml(data.message || data.detail || "识图失败")}}</div>`);
        }} else {{
          appendChatCard("agent", `<span class="stage-pill pass">VISION OCR · ${{escapeHtml(data.engine_mode)}}</span><pre class="report-pre" style="margin:6px 0 0 0">${{escapeHtml(data.summary_markdown || "")}}</pre>`);
          await selectSession(state.sessionId);
        }}
      }} finally {{
        btn.disabled = false; btn.textContent = "📷 财报截图识读 (Vision OCR)";
      }}
    }});

    document.getElementById("btn-voice-query").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const hint = document.getElementById("question-input").value.trim() || "请分析各门店毛鸡MV与净罗阿斯，定位异常亏损门店";
      const btn = document.getElementById("btn-voice-query");
      btn.disabled = true; btn.textContent = "🎙️ 语音转写推演中...";
      try {{
        const fd = new FormData();
        fd.append("transcript_hint", hint);
        fd.append("run_analysis", "true");
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/voice/query`, {{ method: "POST", body: fd }});
        const data = await r.json();
        if (r.ok) {{
          document.getElementById("question-input").value = data.normalized_bi_question || hint;
          appendChatCard("agent", `<span class="stage-pill pass">VOICE BI · ${{escapeHtml(data.engine_mode)}}</span><div><strong>语音转写校准：</strong>${{escapeHtml(data.normalized_bi_question)}}</div><pre class="report-pre" style="margin:6px 0 0 0">${{escapeHtml(((data.analysis_summary || {{}}).report_markdown || "").slice(0, 480))}}</pre>`);
          await selectSession(state.sessionId);
        }}
      }} finally {{
        btn.disabled = false; btn.textContent = "🎙️ 语音商业提问";
      }}
    }});

    document.getElementById("btn-voice-briefing").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const btn = document.getElementById("btn-voice-briefing");
      btn.disabled = true; btn.textContent = "🔊 合成高管简报中...";
      try {{
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/voice/briefing`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ voice: "Kore" }}),
        }});
        const data = await r.json();
        if (r.ok) {{
          const bar = document.getElementById("voice-briefing-bar");
          const player = document.getElementById("voice-briefing-player");
          const dl = document.getElementById("voice-briefing-dl");
          player.src = data.download_url;
          dl.href = data.download_url;
          bar.style.display = "inline-flex";
          appendChatCard("agent", `<span class="stage-pill pass">VOICE BRIEFING · ${{data.duration_seconds}}s WAV</span><div>${{escapeHtml(data.script_text)}}</div>`);
        }}
      }} finally {{
        btn.disabled = false; btn.textContent = "🔊 高管音频简报 (TTS WAV)";
      }}
    }});

    document.getElementById("btn-export-all").addEventListener("click", async () => {{
      if (!state.sessionId) return;
      const btn = document.getElementById("btn-export-all");
      btn.disabled = true; btn.textContent = "正在生成 4 格式...";
      try {{
        const r = await fetch(`/api/v1/sessions/${{state.sessionId}}/exports`, {{
          method: "POST",
          headers: {{ "Content-Type": "application/json" }},
          body: JSON.stringify({{ include_pdf: true, offline_plotlyjs: false }}),
        }});
        const body = await r.json();
        renderExports(body.exports || []);
      }} finally {{
        btn.disabled = false; btn.textContent = "一键生成 4 格式交付包";
      }}
    }});

    loadBootstrap();
  </script>
</body>
</html>"""


__all__ = ["render_workbench_html"]
