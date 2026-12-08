"""Pytest configuration, Page Object fixtures, and automatic summary report hooks."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Generator

import pytest

# Ensure automated-tests/ is importable regardless of working directory
_SUITE_ROOT = Path(__file__).resolve().parent
if str(_SUITE_ROOT) not in sys.path:
    sys.path.insert(0, str(_SUITE_ROOT))

from pages.word_counter_page import WordCounterPage  # noqa: E402
from reporters.summary_reporter import SummaryReporter  # noqa: E402

if TYPE_CHECKING:
    from playwright.sync_api import Page


_SUMMARY_REPORTER_KEY = pytest.StashKey[SummaryReporter]()
_REPORT_PATHS_KEY = pytest.StashKey[dict[str, Path]]()


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--summary-report-dir",
        action="store",
        default=os.environ.get("SUMMARY_REPORT_DIR", str(_SUITE_ROOT / "reports")),
        help="Directory where summary-report.{md,html,json} files are generated.",
    )


def pytest_configure(config: pytest.Config) -> None:
    config.stash[_SUMMARY_REPORTER_KEY] = SummaryReporter(target_url=WordCounterPage.URL)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> Generator[None, Any, None]:
    outcome = yield
    report = outcome.get_result()

    reporter = item.config.stash.get(_SUMMARY_REPORTER_KEY, None)
    if reporter is None:
        return

    docstring = getattr(item.obj, "__doc__", None) if hasattr(item, "obj") else None
    markers = [mark.name for mark in item.iter_markers()]

    reporter.record_phase(
        nodeid=item.nodeid,
        when=report.when,
        outcome=report.outcome,
        duration=getattr(report, "duration", 0.0),
        longrepr_text=getattr(report, "longreprtext", "") or "",
        docstring=docstring,
        markers=markers,
    )


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    reporter = session.config.stash.get(_SUMMARY_REPORTER_KEY, None)
    if reporter is None:
        return

    report_dir = Path(session.config.getoption("--summary-report-dir"))
    paths = reporter.write_reports(report_dir)
    session.config.stash[_REPORT_PATHS_KEY] = paths


def pytest_terminal_summary(
    terminalreporter: Any,
    exitstatus: int,
    config: pytest.Config,
) -> None:
    reporter = config.stash.get(_SUMMARY_REPORTER_KEY, None)
    if reporter is None:
        return

    paths = config.stash.get(_REPORT_PATHS_KEY, None)
    terminalreporter.write_line(reporter.format_console_summary(paths))


@pytest.fixture
def word_counter_page(page: Page) -> WordCounterPage:
    """Open https://wordcounter.net/ with default settings and return the Page Object."""
    wc_page = WordCounterPage(page)
    wc_page.open()
    return wc_page
