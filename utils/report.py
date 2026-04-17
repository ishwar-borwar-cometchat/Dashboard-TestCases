"""Generate a polished, user-friendly HTML report after each run."""

import os
import base64
from datetime import datetime

REPORT_DIR = "reports"


def _encode_screenshot(path):
    """Encode a screenshot as base64 for embedding in HTML."""
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def generate_report(tab_name, steps, screenshot_dir="screenshots", output_dir=None):
    """
    Generate a self-contained HTML report.

    Args:
        tab_name: Name of the tab explored
        steps: List of dicts with keys:
            - name, status (pass/fail/info), url, details
            - screenshot (optional), duration (optional)
        screenshot_dir: Directory containing screenshots
        output_dir: Directory to save report (defaults to REPORT_DIR)
    """
    report_dir = output_dir or REPORT_DIR
    os.makedirs(report_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    safe_name = tab_name.lower().replace(" ", "_").replace("/", "_")
    report_path = f"{report_dir}/{safe_name}_report.html"

    total = len(steps)
    passed = sum(1 for s in steps if s.get("status") == "pass")
    failed = sum(1 for s in steps if s.get("status") == "fail")
    info = sum(1 for s in steps if s.get("status") == "info")
    total_duration = sum(s.get("duration", 0) for s in steps if s.get("duration"))

    # Build step rows grouped by phase
    step_rows = ""
    current_phase = ""
    for i, step in enumerate(steps):
        status = step.get("status", "info")
        name = step.get("name", "")

        # Detect phase headers
        if name.startswith("Discover ") or name.startswith("Page Load") or name == "Final State":
            phase = name
        else:
            phase = current_phase

        status_badge = {
            "pass": '<span class="badge pass">PASS</span>',
            "fail": '<span class="badge fail">FAIL</span>',
            "info": '<span class="badge info">INFO</span>',
        }.get(status, '<span class="badge">—</span>')

        # Screenshot
        screenshot_html = ""
        ss_file = step.get("screenshot", "")
        if ss_file:
            ss_path = f"{screenshot_dir}/{ss_file}"
            b64 = _encode_screenshot(ss_path)
            if b64:
                screenshot_html = f'''
                <div class="ss-container">
                    <button class="ss-toggle" onclick="var img=this.nextElementSibling; img.classList.toggle('hidden'); this.textContent=img.classList.contains('hidden')?'📸 Show Screenshot':'📸 Hide Screenshot'">
                        📸 Show Screenshot
                    </button>
                    <div class="ss-img hidden">
                        <img src="data:image/png;base64,{b64}" alt="Screenshot" loading="lazy" />
                    </div>
                </div>'''

        # Details
        details = step.get("details", "")
        details_escaped = details.replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br>")
        details_html = ""
        if details:
            details_html = f'''
            <div class="details-container">
                <button class="details-toggle" onclick="var d=this.nextElementSibling; d.classList.toggle('hidden'); this.textContent=d.classList.contains('hidden')?'▶ Show Details':'▼ Hide Details'">
                    ▶ Show Details
                </button>
                <div class="details-content hidden">{details_escaped}</div>
            </div>'''

        # Duration
        duration = step.get("duration", "")
        duration_html = f'<span class="duration">{duration:.1f}s</span>' if duration else ""

        # URL
        url = step.get("url", "")
        url_html = f'<div class="step-url">{url}</div>' if url else ""

        step_rows += f'''
        <tr class="step-row {status}">
            <td class="step-num">{i + 1}</td>
            <td class="step-status">{status_badge}</td>
            <td class="step-info">
                <div class="step-name">{name}</div>
                {url_html}
                {details_html}
                {screenshot_html}
            </td>
            <td class="step-duration">{duration_html}</td>
        </tr>'''

    # Pass rate
    pass_rate = round((passed / total) * 100) if total > 0 else 0

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Exploration Report — {tab_name}</title>
<style>
    :root {{
        --bg: #0f1117;
        --card: #1a1d27;
        --border: #2a2d3a;
        --text: #e4e4e7;
        --text-muted: #8b8d97;
        --accent: #6366f1;
        --accent-light: #818cf8;
        --green: #22c55e;
        --green-bg: rgba(34,197,94,0.1);
        --red: #ef4444;
        --red-bg: rgba(239,68,68,0.1);
        --blue: #3b82f6;
        --blue-bg: rgba(59,130,246,0.1);
        --yellow: #eab308;
    }}
    * {{ margin: 0; padding: 0; box-sizing: border-box; }}
    body {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        background: var(--bg);
        color: var(--text);
        line-height: 1.6;
        padding: 32px;
        max-width: 1200px;
        margin: 0 auto;
    }}

    /* Header */
    .header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 32px;
        padding-bottom: 24px;
        border-bottom: 1px solid var(--border);
    }}
    .header-left h1 {{
        font-size: 28px;
        font-weight: 700;
        color: #fff;
        display: flex;
        align-items: center;
        gap: 12px;
    }}
    .header-left h1 .icon {{ font-size: 32px; }}
    .header-left .subtitle {{
        color: var(--text-muted);
        font-size: 14px;
        margin-top: 4px;
    }}
    .header-right {{
        text-align: right;
        color: var(--text-muted);
        font-size: 13px;
    }}
    .header-right .app-id {{
        font-family: 'SF Mono', 'Fira Code', monospace;
        color: var(--accent-light);
        font-size: 12px;
        background: rgba(99,102,241,0.1);
        padding: 2px 8px;
        border-radius: 4px;
    }}

    /* Summary Cards */
    .summary {{
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 16px;
        margin-bottom: 32px;
    }}
    .summary-card {{
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: transform 0.2s;
    }}
    .summary-card:hover {{ transform: translateY(-2px); }}
    .summary-card .num {{
        font-size: 36px;
        font-weight: 700;
        line-height: 1;
    }}
    .summary-card .label {{
        font-size: 12px;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 8px;
    }}
    .summary-card.total .num {{ color: #fff; }}
    .summary-card.passed .num {{ color: var(--green); }}
    .summary-card.failed .num {{ color: var(--red); }}
    .summary-card.info-c .num {{ color: var(--blue); }}
    .summary-card.time .num {{ color: var(--yellow); font-size: 28px; }}

    /* Progress Bar */
    .progress-bar {{
        height: 8px;
        background: var(--card);
        border-radius: 4px;
        margin-bottom: 32px;
        overflow: hidden;
        display: flex;
    }}
    .progress-bar .pass-bar {{ background: var(--green); }}
    .progress-bar .fail-bar {{ background: var(--red); }}
    .progress-bar .info-bar {{ background: var(--blue); }}

    /* Steps Table */
    .steps-section h2 {{
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 16px;
        color: #fff;
    }}
    table {{
        width: 100%;
        border-collapse: separate;
        border-spacing: 0 4px;
    }}
    thead th {{
        text-align: left;
        padding: 12px 16px;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: var(--text-muted);
        border-bottom: 1px solid var(--border);
    }}
    .step-row {{
        background: var(--card);
        transition: background 0.15s;
    }}
    .step-row:hover {{ background: #1f2233; }}
    .step-row td {{
        padding: 14px 16px;
        vertical-align: top;
    }}
    .step-row td:first-child {{ border-radius: 8px 0 0 8px; }}
    .step-row td:last-child {{ border-radius: 0 8px 8px 0; }}
    .step-num {{
        color: var(--text-muted);
        font-size: 13px;
        font-weight: 500;
        width: 40px;
    }}
    .step-status {{ width: 70px; }}
    .step-duration {{
        width: 70px;
        text-align: right;
    }}

    /* Badges */
    .badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.3px;
    }}
    .badge.pass {{ background: var(--green-bg); color: var(--green); }}
    .badge.fail {{ background: var(--red-bg); color: var(--red); }}
    .badge.info {{ background: var(--blue-bg); color: var(--blue); }}

    .step-name {{
        font-weight: 600;
        font-size: 14px;
        color: #fff;
    }}
    .step-url {{
        font-size: 12px;
        color: var(--accent-light);
        font-family: monospace;
        margin-top: 4px;
        word-break: break-all;
    }}
    .duration {{
        font-size: 12px;
        color: var(--text-muted);
        font-family: monospace;
    }}

    /* Details Toggle */
    .details-container {{ margin-top: 8px; }}
    .details-toggle {{
        background: none;
        border: 1px solid var(--border);
        color: var(--text-muted);
        padding: 4px 12px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 12px;
        transition: all 0.15s;
    }}
    .details-toggle:hover {{
        border-color: var(--accent);
        color: var(--accent-light);
    }}
    .details-content {{
        margin-top: 8px;
        padding: 12px;
        background: rgba(0,0,0,0.3);
        border-radius: 8px;
        font-size: 13px;
        color: var(--text-muted);
        line-height: 1.7;
        max-height: 300px;
        overflow-y: auto;
        font-family: monospace;
    }}

    /* Screenshot Toggle */
    .ss-container {{ margin-top: 8px; }}
    .ss-toggle {{
        background: none;
        border: 1px solid var(--border);
        color: var(--text-muted);
        padding: 4px 12px;
        border-radius: 6px;
        cursor: pointer;
        font-size: 12px;
        transition: all 0.15s;
    }}
    .ss-toggle:hover {{
        border-color: var(--accent);
        color: var(--accent-light);
    }}
    .ss-img {{
        margin-top: 8px;
    }}
    .ss-img img {{
        max-width: 100%;
        border-radius: 8px;
        border: 1px solid var(--border);
        box-shadow: 0 4px 24px rgba(0,0,0,0.4);
    }}

    .hidden {{ display: none; }}

    /* Footer */
    .footer {{
        margin-top: 32px;
        padding-top: 16px;
        border-top: 1px solid var(--border);
        text-align: center;
        color: var(--text-muted);
        font-size: 12px;
    }}

    /* Filter buttons */
    .filters {{
        display: flex;
        gap: 8px;
        margin-bottom: 16px;
    }}
    .filter-btn {{
        background: var(--card);
        border: 1px solid var(--border);
        color: var(--text-muted);
        padding: 6px 16px;
        border-radius: 8px;
        cursor: pointer;
        font-size: 13px;
        transition: all 0.15s;
    }}
    .filter-btn:hover, .filter-btn.active {{
        border-color: var(--accent);
        color: var(--accent-light);
        background: rgba(99,102,241,0.1);
    }}
</style>
</head>
<body>

<div class="header">
    <div class="header-left">
        <h1><span class="icon">🎭</span> {tab_name} — Exploration Report</h1>
        <div class="subtitle">Automated UI exploration with Playwright</div>
    </div>
    <div class="header-right">
        <div>{timestamp}</div>
        <div style="margin-top:4px">App ID: <span class="app-id">{safe_name}</span></div>
    </div>
</div>

<div class="summary">
    <div class="summary-card total">
        <div class="num">{total}</div>
        <div class="label">Total Steps</div>
    </div>
    <div class="summary-card passed">
        <div class="num">{passed}</div>
        <div class="label">Passed</div>
    </div>
    <div class="summary-card failed">
        <div class="num">{failed}</div>
        <div class="label">Failed</div>
    </div>
    <div class="summary-card info-c">
        <div class="num">{info}</div>
        <div class="label">Info</div>
    </div>
    <div class="summary-card time">
        <div class="num">{total_duration:.1f}s</div>
        <div class="label">Duration</div>
    </div>
</div>

<div class="progress-bar">
    <div class="pass-bar" style="width:{(passed/total*100) if total else 0}%"></div>
    <div class="fail-bar" style="width:{(failed/total*100) if total else 0}%"></div>
    <div class="info-bar" style="width:{(info/total*100) if total else 0}%"></div>
</div>

<div class="steps-section">
    <div class="filters">
        <button class="filter-btn active" onclick="filterSteps('all', this)">All ({total})</button>
        <button class="filter-btn" onclick="filterSteps('pass', this)">✅ Passed ({passed})</button>
        <button class="filter-btn" onclick="filterSteps('fail', this)">❌ Failed ({failed})</button>
        <button class="filter-btn" onclick="filterSteps('info', this)">ℹ️ Info ({info})</button>
    </div>
    <table>
        <thead>
            <tr>
                <th>#</th>
                <th>Status</th>
                <th>Step</th>
                <th style="text-align:right">Time</th>
            </tr>
        </thead>
        <tbody>
            {step_rows}
        </tbody>
    </table>
</div>

<div class="footer">
    Generated by Playwright Explorer • Pass Rate: {pass_rate}%
</div>

<script>
function filterSteps(status, btn) {{
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    document.querySelectorAll('.step-row').forEach(row => {{
        if (status === 'all') {{
            row.style.display = '';
        }} else {{
            row.style.display = row.classList.contains(status) ? '' : 'none';
        }}
    }});
}}
</script>

</body>
</html>'''

    with open(report_path, "w") as f:
        f.write(html)

    print(f"\n📊 Playwright HTML Report: {report_path}")
    return report_path
