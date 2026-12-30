import base64
import html
import os
from datetime import datetime
from appium.webdriver.webdriver import WebDriver


class CustomReportGenerator:
    def __init__(self, device_profile: str) -> None:
        """Initialize report state for a run on the named device profile."""
        self.device_profile = device_profile
        self.start_time = datetime.now()
        self.scenarios: list[dict] = []
        self._current_scenario: dict | None = None
        self._current_step: dict | None = None

    def start_scenario(self, name: str, feature: str, tags: list[str]) -> None:
        """Start collecting report data for a scenario."""
        self._current_scenario = {
            "name": name,
            "feature": feature,
            "tags": tags,
            "status": "PASSED",
            "duration": 0.0,
            "steps": [],
            "screenshot_b64": None,
            "page_source": None,
            "error_message": None,
        }
        self._current_step = None

    def begin_step(self, keyword: str, name: str) -> None:
        """Start collecting events for the current scenario step."""
        if not self._current_scenario:
            return
        self._current_step = {
            "keyword": keyword,
            "name": name,
            "events": [],
        }

    def record_event(self, message: str = "", screenshot: bytes | None = None) -> None:
        """Add a message and optional PNG screenshot to the current step."""
        if not self._current_scenario or not self._current_step:
            return
        self._current_step["events"].append({
            "message": message,
            "screenshot_b64": (
                base64.b64encode(screenshot).decode("utf-8")
                if screenshot is not None else None
            ),
        })

    def record_step(
        self,
        keyword: str,
        name: str,
        status: str,
        duration: float,
        error_msg: str | None = None,
    ) -> None:
        """Store a step's outcome, duration, and optional failure message."""
        if not self._current_scenario:
            return
        step = self._current_step or {
            "keyword": keyword,
            "name": name,
            "events": [],
        }
        step.update({
            "status": status.upper(),
            "duration": round(duration or 0.0, 2),
            "error": error_msg,
        })
        self._current_scenario["steps"].append(step)
        self._current_step = None
        if status.lower() == "failed":
            self._current_scenario["status"] = "FAILED"
            self._current_scenario["error_message"] = error_msg

    def attach_failure_artifacts(self, driver: WebDriver | None) -> None:
        """Attach the driver's screenshot and page source to the current scenario."""
        if not self._current_scenario or not driver:
            return
        try:
            png_bytes = driver.get_screenshot_as_png()
            self._current_scenario["screenshot_b64"] = base64.b64encode(png_bytes).decode("utf-8")
        except Exception:
            pass
        try:
            self._current_scenario["page_source"] = driver.page_source
        except Exception:
            pass

    def end_scenario(self, status: str, duration: float) -> None:
        """Finalize and store the current scenario's result and duration."""
        if not self._current_scenario:
            return
        self._current_scenario["status"] = status.upper()
        self._current_scenario["duration"] = round(duration or 0.0, 2)
        self.scenarios.append(self._current_scenario)
        self._current_scenario = None

    def generate_html(self) -> str:
        """Write timestamped and latest HTML reports and return the latest path."""
        end_time = datetime.now()
        total_duration = round((end_time - self.start_time).total_seconds(), 2)
        total = len(self.scenarios)
        passed = sum(1 for s in self.scenarios if s["status"] == "PASSED")
        failed = total - passed
        pass_rate = round((passed / total) * 100, 1) if total > 0 else 0.0

        scenario_cards_html = ""
        for idx, s in enumerate(self.scenarios):
            badge_class = "badge-pass" if s["status"] == "PASSED" else "badge-fail"
            tags_html = " ".join(f'<span class="tag">@{html.escape(t)}</span>' for t in s["tags"])

            steps_html = ""
            for step_idx, st in enumerate(s["steps"]):
                st_cls = "step-pass" if st["status"] == "PASSED" else "step-fail"
                err_html = f'<div class="step-error">{html.escape(st["error"])}</div>' if st["error"] else ""
                events_html = ""
                for event in st["events"]:
                    screenshot_html = ""
                    if event["screenshot_b64"]:
                        screenshot_html = f"""
                        <img src="data:image/png;base64,{event['screenshot_b64']}"
                             class="screenshot" onclick="openModal(this.src)"
                             alt="Screenshot for {html.escape(event['message'])}" />
                        """
                    events_html += f"""
                    <div class="step-event">
                        <div class="step-event-message">{html.escape(event["message"])}</div>
                        {screenshot_html}
                    </div>
                    """
                step_toggle_html = ""
                if st["events"]:
                    events_id = f"step-events-{idx}-{step_idx}"
                    step_toggle_html = f"""
                    <button class="step-toggle" type="button"
                            aria-expanded="false" aria-controls="{events_id}"
                            aria-label="Expand custom logs" title="Expand custom logs"
                            onclick="toggleStepEvents('{events_id}', this)">+</button>
                    """
                    events_html = f"""
                    <div class="step-events" id="{events_id}" style="display: none;">
                        {events_html}
                    </div>
                    """
                steps_html += f"""
                <div class="step-row {st_cls}">
                    <span class="step-status">{st["status"]}</span>
                    <span class="step-text"><b>{html.escape(st["keyword"])}</b> {html.escape(st["name"])}</span>
                    {step_toggle_html}
                    <span class="step-time">{st["duration"]}s</span>
                </div>
                {err_html}
                {events_html}
                """

            artifacts_html = ""
            if s["screenshot_b64"]:
                artifacts_html += f"""
                <div class="artifact-box">
                    <h4>Failure Screenshot</h4>
                    <img src="data:image/png;base64,{s['screenshot_b64']}" class="screenshot" onclick="openModal(this.src)" alt="Failure Screenshot" />
                </div>
                """
            if s["page_source"]:
                artifacts_html += f"""
                <details class="dom-box">
                    <summary>View XML DOM Hierarchy</summary>
                    <pre>{html.escape(s['page_source'])}</pre>
                </details>
                """

            scenario_cards_html += f"""
            <div class="scenario-card" data-status="{s['status']}" data-name="{html.escape(s['name'].lower())}">
                <div class="scenario-header" onclick="toggleBody('body-{idx}')">
                    <div>
                        <span class="badge {badge_class}">{s['status']}</span>
                        <span class="scenario-title">{html.escape(s['name'])}</span>
                        <div class="scenario-meta">{html.escape(s['feature'])} {tags_html}</div>
                    </div>
                    <div class="scenario-time">{s['duration']}s &#9662;</div>
                </div>
                <div class="scenario-body" id="body-{idx}" style="display: {'block' if s['status'] == 'FAILED' else 'none'};">
                    {steps_html}
                    {artifacts_html}
                </div>
            </div>
            """

        report_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Appium Automation Report - {html.escape(self.device_profile)}</title>
<style>
  :root {{ --bg: #0f172a; --card: #1e293b; --text: #f8fafc; --muted: #94a3b8; --pass: #22c55e; --fail: #ef4444; --accent: #38bdf8; --border: #334155; }}
  * {{ box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); padding: 24px; }}
  .container {{ max-width: 1100px; margin: 0 auto; }}
  header {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px; }}
  h1 {{ margin: 0; font-size: 24px; }}
  .device-pill {{ background: #0369a1; color: white; padding: 6px 14px; border-radius: 999px; font-size: 13px; font-weight: 600; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; margin-bottom: 24px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 18px; }}
  .kpi-label {{ color: var(--muted); font-size: 13px; text-transform: uppercase; letter-spacing: 0.5px; }}
  .kpi-value {{ font-size: 28px; font-weight: 700; margin-top: 6px; }}
  .kpi-pass {{ color: var(--pass); }}
  .kpi-fail {{ color: var(--fail); }}
  .controls {{ display: flex; gap: 10px; margin-bottom: 18px; flex-wrap: wrap; }}
  .btn {{ background: var(--card); color: var(--text); border: 1px solid var(--border); padding: 8px 16px; border-radius: 8px; cursor: pointer; font-weight: 500; }}
  .btn.active, .btn:hover {{ border-color: var(--accent); color: var(--accent); }}
  #search {{ flex: 1; min-width: 220px; background: var(--card); border: 1px solid var(--border); color: var(--text); padding: 8px 14px; border-radius: 8px; }}
  .scenario-card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; margin-bottom: 12px; overflow: hidden; }}
  .scenario-header {{ padding: 14px 18px; display: flex; justify-content: space-between; align-items: center; cursor: pointer; }}
  .scenario-header:hover {{ background: #26354d; }}
  .badge {{ padding: 3px 9px; border-radius: 6px; font-size: 12px; font-weight: 700; margin-right: 10px; }}
  .badge-pass {{ background: rgba(34,197,94,0.18); color: var(--pass); }}
  .badge-fail {{ background: rgba(239,68,68,0.18); color: var(--fail); }}
  .scenario-title {{ font-weight: 600; font-size: 15px; }}
  .scenario-meta {{ color: var(--muted); font-size: 12px; margin-top: 4px; }}
  .tag {{ background: #334155; padding: 2px 6px; border-radius: 4px; margin-left: 4px; font-size: 11px; }}
  .scenario-time {{ color: var(--muted); font-size: 13px; }}
  .scenario-body {{ border-top: 1px solid var(--border); padding: 14px 18px; background: #0b1120; }}
  .step-row {{ display: flex; justify-content: space-between; padding: 8px 10px; border-radius: 6px; margin-bottom: 6px; font-size: 13px; }}
  .step-pass {{ background: rgba(34,197,94,0.08); }}
  .step-fail {{ background: rgba(239,68,68,0.14); }}
  .step-status {{ font-weight: 700; width: 70px; }}
  .step-text {{ flex: 1; }}
  .step-time {{ color: var(--muted); }}
  .step-toggle {{ width: 24px; flex: 0 0 24px; border: 0; background: transparent; color: var(--accent); cursor: pointer; font-size: 16px; font-weight: 700; }}
  .step-toggle:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 4px; }}
  .step-error {{ background: #450a0a; color: #fecaca; padding: 10px; border-radius: 6px; font-family: monospace; font-size: 12px; margin-bottom: 10px; white-space: pre-wrap; }}
  .step-event {{ background: #1e293b; padding: 10px; border-radius: 6px; margin: 0 0 10px 80px; }}
  .step-event-message {{ white-space: pre-wrap; margin-bottom: 8px; }}
  .artifact-box {{ margin-top: 12px; }}
  .screenshot {{ max-width: 260px; border-radius: 8px; border: 1px solid var(--border); cursor: zoom-in; }}
  .dom-box {{ margin-top: 12px; background: #1e293b; padding: 10px; border-radius: 8px; }}
  .dom-box pre {{ max-height: 280px; overflow: auto; font-size: 11px; color: #cbd5e1; }}
  #modal {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.85); justify-content: center; align-items: center; z-index: 999; }}
  #modal img {{ max-width: 90%; max-height: 90%; border-radius: 8px; }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>Mobile Automation Execution Report</h1>
      <div style="color: var(--muted); font-size: 13px; margin-top: 4px;">Run Date: {end_time.strftime('%Y-%m-%d %H:%M:%S')}</div>
    </div>
    <span class="device-pill">Device: {html.escape(self.device_profile)}</span>
  </header>

  <div class="kpi-grid">
    <div class="kpi"><div class="kpi-label">Total Scenarios</div><div class="kpi-value">{total}</div></div>
    <div class="kpi"><div class="kpi-label">Passed</div><div class="kpi-value kpi-pass">{passed}</div></div>
    <div class="kpi"><div class="kpi-label">Failed</div><div class="kpi-value kpi-fail">{failed}</div></div>
    <div class="kpi"><div class="kpi-label">Pass Rate</div><div class="kpi-value">{pass_rate}%</div></div>
    <div class="kpi"><div class="kpi-label">Total Duration</div><div class="kpi-value">{total_duration}s</div></div>
  </div>

  <div class="controls">
    <button class="btn active" onclick="filterStatus('ALL', this)">All ({total})</button>
    <button class="btn" onclick="filterStatus('PASSED', this)">Passed ({passed})</button>
    <button class="btn" onclick="filterStatus('FAILED', this)">Failed ({failed})</button>
    <input type="text" id="search" placeholder="Search scenario name..." onkeyup="applySearch()" />
  </div>

  <div id="scenarios">
    {scenario_cards_html}
  </div>
</div>

<div id="modal" onclick="this.style.display='none'"><img id="modal-img" /></div>

<script>
  let activeFilter = 'ALL';
  function toggleBody(id) {{
    const el = document.getElementById(id);
    el.style.display = el.style.display === 'none' ? 'block' : 'none';
  }}
  function toggleStepEvents(id, button) {{
    const events = document.getElementById(id);
    const expanded = button.getAttribute('aria-expanded') === 'true';
    events.style.display = expanded ? 'none' : 'block';
    button.setAttribute('aria-expanded', String(!expanded));
    button.setAttribute('aria-label', expanded ? 'Expand custom logs' : 'Collapse custom logs');
    button.title = expanded ? 'Expand custom logs' : 'Collapse custom logs';
    button.textContent = expanded ? '+' : '-';
  }}
  function filterStatus(status, btn) {{
    activeFilter = status;
    document.querySelectorAll('.btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    applyFilters();
  }}
  function applySearch() {{ applyFilters(); }}
  function applyFilters() {{
    const query = document.getElementById('search').value.toLowerCase();
    document.querySelectorAll('.scenario-card').forEach(card => {{
      const matchStatus = activeFilter === 'ALL' || card.dataset.status === activeFilter;
      const matchName = card.dataset.name.includes(query);
      card.style.display = (matchStatus && matchName) ? 'block' : 'none';
    }});
  }}
  function openModal(src) {{
    document.getElementById('modal-img').src = src;
    document.getElementById('modal').style.display = 'flex';
  }}
</script>
</body>
</html>
"""
        report_dir = os.path.join(os.getcwd(), "reports", "html")
        os.makedirs(report_dir, exist_ok=True)
        timestamped_path = os.path.join(report_dir, f"report_{end_time.strftime('%Y%m%d_%H%M%S')}.html")
        latest_path = os.path.join(report_dir, "latest_report.html")

        for path in (timestamped_path, latest_path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(report_html)

        return latest_path
