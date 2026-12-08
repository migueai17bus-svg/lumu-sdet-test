# Lumu SDET Assessment – WordCounter E2E Test Suite

End-to-end automated test suite built with **Python**, **Pytest**, and **Playwright** (Page Object Model) to validate [`https://wordcounter.net/`](https://wordcounter.net/) under its default settings (`# of words`, `# of characters`, and **Top 3 Keyword Density** counts).

---

## 1. Prerequisites

- **Python 3.10+**
- Active internet connection to reach `https://wordcounter.net/`

---

## 2. Setup & Playwright Installation

### 2.1 Clone & Activate Virtual Environment
```bash
git clone https://github.com/migueai17bus-svg/lumu-sdet-test.git
cd lumu-sdet-test

python3 -m venv .venv
source .venv/bin/activate          # macOS / Linux
# .venv\Scripts\activate           # Windows (PowerShell / CMD)
```

### 2.2 Install Python Dependencies (`pytest`, `playwright`, `pytest-playwright`)
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.3 Install Playwright Browsers
```bash
# Default setup (macOS / Windows): install Chromium browser binary
playwright install chromium

# Linux / CI environments: install Chromium + required OS system dependencies
playwright install --with-deps chromium

# Optional: install all supported browsers (Chromium, Firefox, WebKit)
playwright install

# Verify Playwright CLI installation
playwright --version
```

---

## 3. Running the E2E Test Suite

### Full E2E Suite (Headless – Default)
```bash
pytest automated-tests/tests/test_word_counter.py
```

### Full E2E Suite (Headed – Visible Browser)
```bash
pytest automated-tests/tests/test_word_counter.py --headed
```
*(Optional: append `--slowmo 500` to slow down browser actions for visual inspection.)*

### Run by Test Category
```bash
pytest -m happy_path    # 5 core functional scenarios (TC-HP-01 to TC-HP-05)
pytest -m boundary      # 5 boundary/edge scenarios   (TC-BC-01 to TC-BC-05)
pytest -m negative      # 5 negative/noise scenarios  (TC-NEG-01 to TC-NEG-05)
```

### Run Offline Reporter Unit Tests
```bash
pytest automated-tests/tests/test_summary_reporter.py
```

---

## 4. Execution Summary Report

Every test run automatically prints a console summary and generates report files in `automated-tests/reports/` detailing **scenarios executed**, **passed**, and **failed (with concise error descriptions)**:

- `automated-tests/reports/summary-report.html` *(visual dashboard)*
- `automated-tests/reports/summary-report.md` *(Markdown summary)*
- `automated-tests/reports/summary-report.json` *(machine-readable JSON)*

To write reports to a custom folder, pass `--summary-report-dir <PATH>`.

---

## 5. Continuous Integration (GitHub Actions)

The CI pipeline (`.github/workflows/ci.yml`) runs automatically on `push` to `main`, `pull_request` targeting `main`, and manually via **Actions -> CI -> Run workflow** (`workflow_dispatch`):

- **Jobs (Python 3.12 on Ubuntu):**
  - `Unit Tests (Reporter & Parsers)` – Runs `test_summary_reporter.py` quickly without installing browser binaries.
  - `E2E Tests (Playwright Chromium)` – Installs Chromium (`playwright install --with-deps chromium`) and executes all 15 E2E scenarios in `test_word_counter.py`.
- **Where to Inspect Reports & Artifacts:**
  - **Live Run Summary:** Open the workflow run in the GitHub **Actions** tab to view `summary-report.md` rendered directly inside the job summary page.
  - **Artifacts (14-day retention):** Scroll to the **Artifacts** section of the workflow run to download `e2e-test-reports` and `unit-test-reports` (`summary-report.{html,md,json}` plus any Playwright failure traces, screenshots, and videos under `test-results/`).

---

## 6. Project Structure

```text
├── .github/workflows/ci.yml                     # GitHub Actions CI pipeline (unit + Playwright E2E)
├── pytest.ini                                   # Pytest settings and test markers
├── requirements.txt                             # Python dependencies
└── automated-tests/
    ├── TEST_CASES.md                            # Catalog of all 15 E2E test scenarios
    ├── conftest.py                              # Playwright fixtures and reporting hooks
    ├── pages/
    │   └── word_counter_page.py                 # Page Object Model for wordcounter.net
    ├── reporters/
    │   └── summary_reporter.py                  # HTML / Markdown / JSON summary generator
    ├── reports/                                 # Auto-generated execution summary reports
    └── tests/
        ├── test_word_counter.py                 # 15 E2E scenarios (happy_path, boundary, negative)
        └── test_summary_reporter.py             # Offline unit tests for reporter & parsers
```
## 7. Word Frequency Counter

Standalone Python CLI utility (`word-frequency-counter/word_frequency.py`) using only the Python standard library (`re`, `sys`). It reads a UTF-8 text file line by line and outputs the total word count, total character count (excluding line breaks), and a descending word frequency histogram.

### Run on the Sample File
```bash
python3 word-frequency-counter/word_frequency.py word-frequency-counter/sample.txt
```

### Example Output
```text
16 words
116 characters

lumu: 6
illuminates: 3
attacks: 2
and: 2
adversaries: 2
all: 1
```

### Key Details & Complexity
- **Tokenization & Ordering:** Words are normalized to lowercase and extracted using the regex `\w+`; results are sorted descending by count, preserving first-appearance order on ties.
- **Character Counting:** Trailing `\r` and `\n` line breaks are stripped before counting characters.
- **Error Handling:** Validates CLI arguments and handles `FileNotFoundError`, `IsADirectoryError`, `PermissionError`, and `UnicodeDecodeError` by printing an error to `stderr` and exiting with status `1`.
- **Time Complexity:** `O(C + U log U)` — processes all `C` characters in a single pass (`O(C)`) with `O(1)` average dictionary lookups, then sorts `U` unique words using Timsort (`O(U log U)`).
- **Space Complexity:** `O(U + L)` — streams one line at a time (`L` characters in memory) while storing only the `U` unique words and their counts.

---
