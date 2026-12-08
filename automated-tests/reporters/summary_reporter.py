"""Mandatory test execution summary reporter (Markdown, HTML, JSON, and CLI).

Satisfies the assessment requirement:
"It's mandatory to generate a summary report showing how many scenarios were
executed, how many passed, and how many failed with it's error description."
"""

from __future__ import annotations

import html
import json
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

ScenarioStatus = Literal["PASSED", "FAILED", "SKIPPED"]

_SCENARIO_ID_PATTERN = re.compile(r"\b(TC-[A-Z]+-\d+)\b")


def extract_concise_error(longrepr_text: str) -> str:
    """Extract a clean, human-readable error description from a Pytest traceback."""
    if not longrepr_text or not longrepr_text.strip():
        return "Unknown failure (no traceback provided)."

    lines = [line.rstrip() for line in longrepr_text.strip().splitlines()]
    error_lines = [
        line[1:].strip()
        for line in lines
        if line.lstrip().startswith("E ")
    ]
    if error_lines:
        return "\n".join(error_lines)

    non_empty = [line.strip() for line in lines if line.strip()]
    tail = non_empty[-5:] if len(non_empty) > 5 else non_empty
    return "\n".join(tail)


def parse_scenario_metadata(nodeid: str, docstring: str | None) -> tuple[str, str]:
    """Derive (scenario_id, title) from a test's docstring or Pytest nodeid."""
    if docstring and docstring.strip():
        first_line = docstring.strip().splitlines()[0].strip()
        match = _SCENARIO_ID_PATTERN.search(first_line)
        if match:
            scenario_id = match.group(1)
            cleaned_title = re.sub(rf"^{re.escape(scenario_id)}\s*[:\-–]?\s*", "", first_line)
            return scenario_id, (cleaned_title or first_line)
        return nodeid.split("::")[-1], first_line

    test_func = nodeid.split("::")[-1]
    return test_func, test_func


@dataclass
class ScenarioResult:
    """Execution outcome for a single test scenario."""

    nodeid: str
    scenario_id: str
    title: str
    category: str
    status: ScenarioStatus = "PASSED"
    duration_seconds: float = 0.0
    error_description: str | None = None


@dataclass
class SummaryReportData:
    """Aggregated summary metrics and per-scenario outcomes for a test run."""

    target_url: str
    generated_at_utc: str
    total_executed: int
    total_passed: int
    total_failed: int
    total_skipped: int
    total_duration_seconds: float
    scenarios: list[ScenarioResult] = field(default_factory=list)

    @property
    def failed_scenarios(self) -> list[ScenarioResult]:
        return [s for s in self.scenarios if s.status == "FAILED"]

    @property
    def pass_rate_percent(self) -> float:
        if self.total_executed == 0:
            return 0.0
        return round((self.total_passed / self.total_executed) * 100.0, 2)


class SummaryReporter:
    """Collects Pytest test phase outcomes and writes summary reports."""

    KNOWN_CATEGORIES = ("happy_path", "boundary", "negative", "unit")

    def __init__(self, target_url: str = "https://wordcounter.net/") -> None:
        self.target_url = target_url
        self._records: dict[str, ScenarioResult] = {}

    def record_phase(
        self,
        *,
        nodeid: str,
        when: str,
        outcome: str,
        duration: float,
        longrepr_text: str = "",
        docstring: str | None = None,
        markers: tuple[str, ...] | list[str] = (),
    ) -> None:
        """Record a Pytest phase report ('setup', 'call', or 'teardown') for a scenario."""
        category = next((m for m in markers if m in self.KNOWN_CATEGORIES), "general")
        scenario_id, title = parse_scenario_metadata(nodeid, docstring)

        record = self._records.get(nodeid)
        if record is None:
            record = ScenarioResult(
                nodeid=nodeid,
                scenario_id=scenario_id,
                title=title,
                category=category,
            )
            self._records[nodeid] = record

        record.duration_seconds += max(0.0, float(duration))

        if outcome == "failed":
            concise_error = extract_concise_error(longrepr_text)
            phase_prefix = f"[{when} error] " if when != "call" else ""
            formatted_error = f"{phase_prefix}{concise_error}"
            if record.status == "FAILED" and record.error_description:
                record.error_description = f"{record.error_description}\n{formatted_error}"
            else:
                record.status = "FAILED"
                record.error_description = formatted_error
        elif outcome == "skipped" and record.status != "FAILED":
            record.status = "SKIPPED"
            if longrepr_text:
                record.error_description = extract_concise_error(longrepr_text)
        elif outcome == "passed" and when == "call" and record.status != "FAILED":
            record.status = "PASSED"

    def build_summary(self) -> SummaryReportData:
        """Build an immutable snapshot of the collected execution summary."""
        scenarios = list(self._records.values())
        passed = sum(1 for s in scenarios if s.status == "PASSED")
        failed = sum(1 for s in scenarios if s.status == "FAILED")
        skipped = sum(1 for s in scenarios if s.status == "SKIPPED")
        executed = passed + failed
        total_duration = round(sum(s.duration_seconds for s in scenarios), 3)

        return SummaryReportData(
            target_url=self.target_url,
            generated_at_utc=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            total_executed=executed,
            total_passed=passed,
            total_failed=failed,
            total_skipped=skipped,
            total_duration_seconds=total_duration,
            scenarios=scenarios,
        )

    def write_reports(self, output_dir: Path | str) -> dict[str, Path]:
        """Write Markdown, HTML, and JSON summary reports to output_dir."""
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)
        summary = self.build_summary()

        md_file = out_path / "summary-report.md"
        html_file = out_path / "summary-report.html"
        json_file = out_path / "summary-report.json"

        md_file.write_text(self.render_markdown(summary), encoding="utf-8")
        html_file.write_text(self.render_html(summary), encoding="utf-8")
        json_file.write_text(self.render_json(summary), encoding="utf-8")

        return {"markdown": md_file, "html": html_file, "json": json_file}

    def format_console_summary(self, report_paths: dict[str, Path] | None = None) -> str:
        """Render a concise terminal summary block at the end of a test run."""
        summary = self.build_summary()
        lines = [
            "",
            "=" * 78,
            "AUTOMATED TEST SUITE - EXECUTION SUMMARY REPORT",
            "=" * 78,
            f"Target Application : {summary.target_url}",
            f"Generated At       : {summary.generated_at_utc}",
            f"Scenarios Executed : {summary.total_executed}",
            f"Scenarios Passed   : {summary.total_passed}",
            f"Scenarios Failed   : {summary.total_failed}",
        ]
        if summary.total_skipped:
            lines.append(f"Scenarios Skipped  : {summary.total_skipped}")
        lines.append(f"Pass Rate          : {summary.pass_rate_percent:.2f}%")
        lines.append(f"Total Duration     : {summary.total_duration_seconds:.2f}s")
        lines.append("-" * 78)

        if summary.failed_scenarios:
            lines.append("FAILED SCENARIOS & ERROR DESCRIPTIONS:")
            for item in summary.failed_scenarios:
                lines.append(f"  [FAILED] {item.scenario_id} - {item.title} ({item.nodeid})")
                err = item.error_description or "No error description captured."
                for err_line in err.splitlines():
                    lines.append(f"      -> {err_line}")
        else:
            lines.append("FAILED SCENARIOS   : None (0 failures)")

        if report_paths:
            lines.append("-" * 78)
            lines.append("Generated Summary Report Files:")
            for fmt, path in report_paths.items():
                lines.append(f"  - {fmt.upper():8s}: {path}")

        lines.append("=" * 78)
        return "\n".join(lines)

    @staticmethod
    def render_json(summary: SummaryReportData) -> str:
        payload = asdict(summary)
        payload["pass_rate_percent"] = summary.pass_rate_percent
        return json.dumps(payload, indent=2) + "\n"

    @staticmethod
    def render_markdown(summary: SummaryReportData) -> str:
        lines = [
            "# Automated Test Suite – Summary Report",
            "",
            f"- **Target URL:** {summary.target_url}",
            f"- **Generated At:** {summary.generated_at_utc}",
            f"- **Total Duration:** `{summary.total_duration_seconds:.2f}s`",
            "",
            "## Execution Summary",
            "",
            "| Metric | Count |",
            "|---|---|",
            f"| **Scenarios Executed** | **{summary.total_executed}** |",
            f"| **Passed** | **{summary.total_passed}** |",
            f"| **Failed** | **{summary.total_failed}** |",
            f"| Skipped | {summary.total_skipped} |",
            f"| Pass Rate | {summary.pass_rate_percent:.2f}% |",
            "",
            "## Failed Scenarios & Error Descriptions",
            "",
        ]

        if not summary.failed_scenarios:
            lines.append("No scenarios failed during this execution (`0` failures).")
            lines.append("")
        else:
            for item in summary.failed_scenarios:
                lines.extend(
                    [
                        f"### `{item.scenario_id}` – {item.title}",
                        f"- **Test Node:** `{item.nodeid}`",
                        f"- **Category:** `{item.category}`",
                        "- **Error Description:**",
                        "```text",
                        item.error_description or "No error description available.",
                        "```",
                        "",
                    ]
                )

        lines.extend(
            [
                "## All Scenarios Detail",
                "",
                "| ID | Category | Scenario | Status | Duration |",
                "|---|---|---|---|---|",
            ]
        )
        for s in summary.scenarios:
            safe_title = s.title.replace("|", "\\|")
            lines.append(
                f"| `{s.scenario_id}` | `{s.category}` | {safe_title} | "
                f"**{s.status}** | `{s.duration_seconds:.2f}s` |"
            )
        lines.append("")
        return "\n".join(lines)

    @staticmethod
    def render_html(summary: SummaryReportData) -> str:
        rows_html: list[str] = []
        for s in summary.scenarios:
            badge_cls = {
                "PASSED": "status-passed",
                "FAILED": "status-failed",
                "SKIPPED": "status-skipped",
            }.get(s.status, "status-skipped")
            err_cell = (
                f"<pre>{html.escape(s.error_description)}</pre>"
                if s.status == "FAILED" and s.error_description
                else "&mdash;"
            )
            rows_html.append(
                "<tr>"
                f"<td><code>{html.escape(s.scenario_id)}</code></td>"
                f"<td><code>{html.escape(s.category)}</code></td>"
                f"<td>{html.escape(s.title)}</td>"
                f"<td><span class='badge {badge_cls}'>{html.escape(s.status)}</span></td>"
                f"<td>{s.duration_seconds:.2f}s</td>"
                f"<td>{err_cell}</td>"
                "</tr>"
            )

        failures_section = "<p class='ok-msg'>No failed scenarios (0 failures).</p>"
        if summary.failed_scenarios:
            failure_cards = []
            for f_item in summary.failed_scenarios:
                failure_cards.append(
                    "<div class='failure-card'>"
                    f"<h3><code>{html.escape(f_item.scenario_id)}</code> &ndash; {html.escape(f_item.title)}</h3>"
                    f"<p class='meta'>Node: <code>{html.escape(f_item.nodeid)}</code> | Category: <code>{html.escape(f_item.category)}</code></p>"
                    f"<pre>{html.escape(f_item.error_description or 'No error description available.')}</pre>"
                    "</div>"
                )
            failures_section = "\n".join(failure_cards)

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>WordCounter Automated Test Summary Report</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 32px; color: #1f2937; background: #f9fafb; }}
    .container {{ max-width: 1120px; margin: 0 auto; background: #ffffff; padding: 28px 32px; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.08); }}
    h1 {{ margin-top: 0; font-size: 1.6rem; }}
    .meta {{ color: #6b7280; font-size: 0.9rem; }}
    .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 20px 0 28px; }}
    .kpi {{ padding: 16px; border-radius: 8px; border: 1px solid #e5e7eb; background: #f8fafc; }}
    .kpi .label {{ font-size: 0.82rem; text-transform: uppercase; color: #64748b; letter-spacing: 0.04em; }}
    .kpi .value {{ font-size: 1.8rem; font-weight: 700; margin-top: 4px; }}
    .kpi.passed .value {{ color: #15803d; }}
    .kpi.failed .value {{ color: #b91c1c; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 0.92rem; }}
    th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #e5e7eb; vertical-align: top; }}
    th {{ background: #f3f4f6; font-weight: 600; }}
    .badge {{ display: inline-block; padding: 3px 9px; border-radius: 999px; font-size: 0.78rem; font-weight: 600; }}
    .status-passed {{ background: #dcfce7; color: #166534; }}
    .status-failed {{ background: #fee2e2; color: #991b1b; }}
    .status-skipped {{ background: #fef3c7; color: #92400e; }}
    .failure-card {{ border-left: 4px solid #dc2626; background: #fef2f2; padding: 12px 16px; border-radius: 6px; margin-bottom: 12px; }}
    .failure-card h3 {{ margin: 0 0 6px; font-size: 1rem; color: #991b1b; }}
    pre {{ margin: 6px 0 0; white-space: pre-wrap; word-break: break-word; font-size: 0.83rem; background: #111827; color: #f9fafb; padding: 10px; border-radius: 6px; }}
    .ok-msg {{ color: #15803d; font-weight: 600; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>Automated Test Suite &ndash; Execution Summary Report</h1>
    <p class="meta">Target: <a href="{html.escape(summary.target_url)}">{html.escape(summary.target_url)}</a> | Generated: {html.escape(summary.generated_at_utc)} | Duration: {summary.total_duration_seconds:.2f}s</p>
    <div class="kpis">
      <div class="kpi"><div class="label">Scenarios Executed</div><div class="value">{summary.total_executed}</div></div>
      <div class="kpi passed"><div class="label">Passed</div><div class="value">{summary.total_passed}</div></div>
      <div class="kpi failed"><div class="label">Failed</div><div class="value">{summary.total_failed}</div></div>
      <div class="kpi"><div class="label">Pass Rate</div><div class="value">{summary.pass_rate_percent:.1f}%</div></div>
    </div>
    <h2>Failed Scenarios &amp; Error Descriptions</h2>
    {failures_section}
    <h2>Scenario Breakdown</h2>
    <table>
      <thead>
        <tr><th>ID</th><th>Category</th><th>Scenario</th><th>Status</th><th>Duration</th><th>Error Description</th></tr>
      </thead>
      <tbody>
        {"".join(rows_html)}
      </tbody>
    </table>
  </div>
</body>
</html>
"""
