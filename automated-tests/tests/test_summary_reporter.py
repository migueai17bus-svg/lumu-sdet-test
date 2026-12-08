"""Offline unit tests for SummaryReporter and WordCounterPage parsing helpers.

Compatible with both `pytest` and standard library `python3 -m unittest`.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

_SUITE_ROOT = Path(__file__).resolve().parents[1]
if str(_SUITE_ROOT) not in sys.path:
    sys.path.insert(0, str(_SUITE_ROOT))

from pages.word_counter_page import (  # noqa: E402
    build_summary_counter_pattern,
    parse_keyword_badge,
)
from reporters.summary_reporter import (  # noqa: E402
    SummaryReporter,
    extract_concise_error,
    parse_scenario_metadata,
)


class WordCounterParserTests(unittest.TestCase):
    """Unit tests for POM badge and counter banner regex helpers."""

    def test_parse_keyword_badge_valid(self) -> None:
        self.assertEqual(parse_keyword_badge(" 4 (40%)"), (4, 40))
        self.assertEqual(parse_keyword_badge("300 (50%)"), (300, 50))
        self.assertEqual(parse_keyword_badge(" 1,250 (75%)"), (1250, 75))

    def test_parse_keyword_badge_invalid_raises(self) -> None:
        with self.assertRaises(ValueError):
            parse_keyword_badge("invalid badge")

    def test_build_summary_counter_pattern_plural_singular_and_thousands(self) -> None:
        zero_pat = build_summary_counter_pattern(0, 0)
        self.assertRegex(" 0 words 0 characters", zero_pat)

        singular_pat = build_summary_counter_pattern(1, 1)
        self.assertRegex(" 1 word 1 character", singular_pat)
        self.assertNotRegex(" 1 words 1 characters", singular_pat)

        mixed_pat = build_summary_counter_pattern(1, 5)
        self.assertRegex(" 1 word 5 characters", mixed_pat)

        thousands_pat = build_summary_counter_pattern(600, 5099)
        self.assertRegex(" 600 words 5,099 characters", thousands_pat)


class SummaryReporterTests(unittest.TestCase):
    """Unit tests verifying mandatory executed/passed/failed + error description reports."""

    def test_extract_concise_error_prefers_pytest_e_lines(self) -> None:
        sample_trace = (
            "def test_sample():\n"
            ">       assert actual == expected\n"
            "E       AssertionError: Expected 10 words, got 9\n"
            "E       assert 9 == 10\n"
            "tests/test_word_counter.py:42: AssertionError"
        )
        extracted = extract_concise_error(sample_trace)
        self.assertIn("AssertionError: Expected 10 words, got 9", extracted)
        self.assertNotIn("def test_sample", extracted)

    def test_parse_scenario_metadata_extracts_id_and_title(self) -> None:
        sid, title = parse_scenario_metadata(
            "tests/test_word_counter.py::test_hp_01",
            "TC-HP-01: Validate standard text counts.",
        )
        self.assertEqual(sid, "TC-HP-01")
        self.assertEqual(title, "Validate standard text counts.")

    def test_summary_reporter_tracks_passed_failed_and_writes_all_formats(self) -> None:
        reporter = SummaryReporter(target_url="https://wordcounter.net/")

        # Scenario 1: Passed
        reporter.record_phase(
            nodeid="tests/test_word_counter.py::test_hp_01",
            when="setup",
            outcome="passed",
            duration=0.25,
            docstring="TC-HP-01: Happy path scenario",
            markers=["happy_path"],
        )
        reporter.record_phase(
            nodeid="tests/test_word_counter.py::test_hp_01",
            when="call",
            outcome="passed",
            duration=1.15,
            docstring="TC-HP-01: Happy path scenario",
            markers=["happy_path"],
        )
        reporter.record_phase(
            nodeid="tests/test_word_counter.py::test_hp_01",
            when="teardown",
            outcome="passed",
            duration=0.10,
            docstring="TC-HP-01: Happy path scenario",
            markers=["happy_path"],
        )

        # Scenario 2: Failed with AssertionError
        reporter.record_phase(
            nodeid="tests/test_word_counter.py::test_neg_01",
            when="setup",
            outcome="passed",
            duration=0.20,
            docstring="TC-NEG-01: Spaces only input",
            markers=["negative"],
        )
        reporter.record_phase(
            nodeid="tests/test_word_counter.py::test_neg_01",
            when="call",
            outcome="failed",
            duration=0.80,
            longrepr_text="E   AssertionError: Locator '#word_count' expected '0', actual '1'",
            docstring="TC-NEG-01: Spaces only input",
            markers=["negative"],
        )
        reporter.record_phase(
            nodeid="tests/test_word_counter.py::test_neg_01",
            when="teardown",
            outcome="passed",
            duration=0.05,
            docstring="TC-NEG-01: Spaces only input",
            markers=["negative"],
        )

        summary = reporter.build_summary()
        self.assertEqual(summary.total_executed, 2)
        self.assertEqual(summary.total_passed, 1)
        self.assertEqual(summary.total_failed, 1)
        self.assertEqual(summary.pass_rate_percent, 50.0)
        self.assertEqual(len(summary.failed_scenarios), 1)
        self.assertIn(
            "Locator '#word_count' expected '0', actual '1'",
            summary.failed_scenarios[0].error_description or "",
        )

        with tempfile.TemporaryDirectory() as tmp_dir:
            paths = reporter.write_reports(tmp_dir)
            md_content = paths["markdown"].read_text(encoding="utf-8")
            html_content = paths["html"].read_text(encoding="utf-8")
            json_payload = json.loads(paths["json"].read_text(encoding="utf-8"))

            self.assertIn("| **Scenarios Executed** | **2** |", md_content)
            self.assertIn("| **Passed** | **1** |", md_content)
            self.assertIn("| **Failed** | **1** |", md_content)
            self.assertIn("Locator '#word_count' expected '0', actual '1'", md_content)
            self.assertIn("TC-NEG-01", html_content)
            self.assertEqual(json_payload["total_executed"], 2)
            self.assertEqual(json_payload["total_passed"], 1)
            self.assertEqual(json_payload["total_failed"], 1)


if __name__ == "__main__":
    unittest.main()
