# AGENTS.md – Lumu Technologies SDET Technical Assessment

This document provides architectural context, coding conventions, verified DOM specifications, and execution instructions for engineers and AI agents working in this repository.

---

## 1. Project Overview

This repository contains the complete solution for the **Lumu Technologies Software Developer Engineer in Test (SDET)** assessment:

1. **Point 1 (`automated-tests/`):** End-to-end automated test suite (Python + Pytest + Playwright) validating word counts, character counts, and Top 3 Keyword Density on `https://wordcounter.net/` under default website settings, producing a mandatory execution summary report.
2. **Point 2 (`docs/failure-report.md`):** Exploratory manual testing report detailing defects and improvement opportunities on `https://wordcounter.net/`.
3. **Point 3 (`docs/ux-report.md`):** UX review identifying 3 reproducible usability issues in a well-known public web application.
4. **Point 4 (`word-frequency-counter/`):** Custom Python word-frequency, word-count, and character-count algorithm with descending histogram output, unit tests, and computational complexity analysis.

---

## 2. Hard Assessment Rules (Point 1)

When modifying or extending `automated-tests/`, strictly enforce these requirements:

- **Never modify website settings:** Always test `https://wordcounter.net/` using its out-of-the-box default settings (default `x1` tab in Keyword Density, default stop-word filtering, default options).
- **Core validations:** Every scenario must validate the expected behavior across:
  1. `# of words`
  2. `# of characters`
  3. Top repeated words (up to Top 3) and their exact repetition counts in the **Keyword Density** section.
- **Mandatory Summary Report:** Every test run must automatically generate a summary report showing:
  - Number of scenarios executed
  - Number of scenarios passed
  - Number of scenarios failed, **including the failure error description** for each failed scenario
- **No arbitrary sleeps:** Never use `time.sleep()`. Use Playwright's auto-retrying `expect(...)` assertions to handle reactive DOM updates deterministically.
- **Language convention:** All code, docstrings, test descriptions, reports, and documentation (`README.md`, `AGENTS.md`, `docs/*`) must be written in clear **English**.

---

## 3. Tech Stack & Architecture

- **Language:** Python 3.10+
- **Test Runner:** `pytest`
- **Browser Automation:** `playwright` + `pytest-playwright` (Chromium headless by default; supports `--headed` and cross-browser flags)
- **Design Pattern:** Page Object Model (`automated-tests/pages/word_counter_page.py`)
- **Reporting:** Custom Pytest hook plugin (`automated-tests/conftest.py` + `automated-tests/reporters/summary_reporter.py`) emitting:
  - Terminal summary table
  - `automated-tests/reports/summary-report.md`
  - `automated-tests/reports/summary-report.html`
  - `automated-tests/reports/summary-report.json`

### Test Categorization (Pytest Markers)

All end-to-end tests are classified into three explicit markers configured in `pytest.ini`:
- `@pytest.mark.happy_path` — Core functional workflows with standard single-line, multi-line, punctuated, hyphenated, and dynamically edited inputs.
- `@pytest.mark.boundary` — Edge values: empty text (`0`), 1-character / 1-word singular labels, fewer than 3 unique keywords, tied Top-3 frequencies, and high-volume payloads.
- `@pytest.mark.negative` — Whitespace-only, newline-only, symbol-only, stop-word-only, and mixed numeric/symbol inputs verifying non-word tokens do not corrupt counts or Keyword Density.

---

## 4. Verified DOM & Behavioral Specification (`https://wordcounter.net/`)

All selectors below were verified directly against the live `https://wordcounter.net/` DOM under default settings:

| UI Element | Verified CSS Selector | Format / Notes |
|---|---|---|
| Main Textarea Editor | `textarea#box` | Accepts `.fill()` and keyboard events; triggers live recalculation |
| Top Summary Counter | `#top_counter h1 span.counted[data-tr-detail="words_characters"]` | `" <N> word(s) <M> character(s)"` (singular `"1 word"`, `"1 character"`) |
| Bottom Footer Counter | `.panel-footer h4 span.counted[data-tr-detail="words_characters"]` | Mirrors top summary counter text |
| Sidebar Word Count | `#word_count` | Integer text (e.g., `"0"`, `"16"`) inside `#details_panel` |
| Sidebar Character Count | `#character_count` | Integer text (e.g., `"0"`, `"116"`) inside `#details_panel` |
| Keyword Density Panel | `#kwd-density` | Expanded by default (`aria-expanded="true"`) |
| Default Keyword Tab (`x1`) | `#consecutive-1-link` | Active by default (has class `active_consecutive`) |
| Keyword Items List | `#kwd-accordion-data a.list-group-item` | Ordered descending by repetition count; ties preserve first-appearance order |
| Keyword Word Text | `#kwd-accordion-data a.list-group-item > span.word` | Normalized lowercase keyword text (e.g., `"cybersecurity"`) |
| Keyword Count & Pct Badge | `#kwd-accordion-data a.list-group-item > span.badge` | `" <count> (<pct>%)"`, e.g., `" 4 (40%)"` |
| Empty Keyword Density Msg | `#kwd-accordion-data p.message_for_empty_panel` | `"Start typing your document to get a list of most used keywords"` |

### Default Counting & Filtering Rules Observed on Live Site

1. **Line breaks (`\n`):** Excluded from character count (e.g., `"a\nb"` -> `2` words, `2` characters; `"\n\n\n"` -> `0` words, `0` characters).
2. **Spaces (`" "`):** Included in character count, excluded from word count (`"     "` -> `0` words, `5` characters).
3. **English stop words:** Common stop words (`a`, `and`, `the`, `or`, `but`, `in`, `on`, `at`, `to`, `for`, `of`, `with`, etc.) are counted in `#word_count` and `#character_count`, but excluded from `Keyword Density` (`x1`). Note that `"all"` is *not* filtered as a stop word by the site.
4. **Numbers (`123`, `456`):** Counted as words in `#word_count` and characters in `#character_count`, but excluded from `Keyword Density`.
5. **Pure symbols (`@#$%`):** Counted in `#character_count`, excluded from `#word_count` and `Keyword Density`.
6. **Hyphenated words (`test-case`, `end-to-end`):** Counted as a single word and preserved intact in `Keyword Density`.
7. **Case & punctuation (`Security,`, `SECURITY!`):** Normalized to lowercase with attached punctuation stripped in `Keyword Density`, while punctuation characters are included in `#character_count`.
8. **Thousands formatting (`>= 1,000`):** Counts `>= 1,000` in `#top_counter`, `.panel-footer`, `#word_count`, and `#character_count` are formatted with comma thousands separators (e.g., `5099` displays as `"5,099"`).

---

## 5. Setup & Execution Commands

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies and Chromium browser for Playwright
pip install -r requirements.txt
playwright install chromium

# 3. Run the entire automated test suite (generates summary reports automatically)
pytest automated-tests/tests/test_word_counter.py

# 4. Run by test category
pytest -m happy_path
pytest -m boundary
pytest -m negative

# 5. Run in headed mode (visual browser)
pytest automated-tests/tests/test_word_counter.py --headed

# 6. Run reporter unit tests (verifies pass/fail summary & error description formatting offline)
pytest automated-tests/tests/test_summary_reporter.py
```
