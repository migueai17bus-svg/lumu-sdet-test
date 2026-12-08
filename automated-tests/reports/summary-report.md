# Automated Test Suite – Summary Report

- **Target URL:** https://wordcounter.net/
- **Generated At:** 2026-12-08 08:36:20 UTC
- **Total Duration:** `31.64s`

## Execution Summary

| Metric | Count |
|---|---|
| **Scenarios Executed** | **21** |
| **Passed** | **21** |
| **Failed** | **0** |
| Skipped | 0 |
| Pass Rate | 100.00% |

## Failed Scenarios & Error Descriptions

No scenarios failed during this execution (`0` failures).

## All Scenarios Detail

| ID | Category | Scenario | Status | Duration |
|---|---|---|---|---|
| `test_build_summary_counter_pattern_plural_singular_and_thousands` | `general` | test_build_summary_counter_pattern_plural_singular_and_thousands | **PASSED** | `0.00s` |
| `test_parse_keyword_badge_invalid_raises` | `general` | test_parse_keyword_badge_invalid_raises | **PASSED** | `0.00s` |
| `test_parse_keyword_badge_valid` | `general` | test_parse_keyword_badge_valid | **PASSED** | `0.00s` |
| `test_extract_concise_error_prefers_pytest_e_lines` | `general` | test_extract_concise_error_prefers_pytest_e_lines | **PASSED** | `0.00s` |
| `test_parse_scenario_metadata_extracts_id_and_title` | `general` | test_parse_scenario_metadata_extracts_id_and_title | **PASSED** | `0.00s` |
| `test_summary_reporter_tracks_passed_failed_and_writes_all_formats` | `general` | test_summary_reporter_tracks_passed_failed_and_writes_all_formats | **PASSED** | `0.00s` |
| `TC-HP-01` | `happy_path` | Validate words, characters, and distinct Top 3 keywords on standard text. | **PASSED** | `2.36s` |
| `TC-HP-02` | `happy_path` | Validate multi-line paragraph counts and default stop-word exclusion. | **PASSED** | `2.12s` |
| `TC-HP-03` | `happy_path` | Validate mixed-case and punctuated words normalize in Keyword Density. | **PASSED** | `0.95s` |
| `TC-HP-04` | `happy_path` | Validate live reactive update of words, characters, and Top 3 on edit. | **PASSED** | `1.06s` |
| `TC-HP-05` | `happy_path` | Validate hyphenated compound words remain intact in counts and Top 3. | **PASSED** | `0.89s` |
| `TC-BC-01` | `boundary` | Validate zero-state boundary on initial load and after clearing text. | **PASSED** | `4.01s` |
| `TC-BC-02` | `boundary` | Validate minimum non-empty boundary (1 word / 1 character singular labels). | **PASSED** | `2.88s` |
| `TC-BC-03` | `boundary` | Validate Keyword Density when fewer than 3 unique keywords exist. | **PASSED** | `0.95s` |
| `TC-BC-04` | `boundary` | Validate tie-breaking order when Top 3 keywords have equal repetitions. | **PASSED** | `2.08s` |
| `TC-BC-05` | `boundary` | Validate high-volume 600-word payload accuracy across counters and Top 3. | **PASSED** | `0.97s` |
| `TC-NEG-01` | `negative` | Validate spaces-only input counts characters but 0 words and 0 keywords. | **PASSED** | `2.82s` |
| `TC-NEG-02` | `negative` | Validate line-breaks-only input does not inflate words or characters. | **PASSED** | `3.00s` |
| `TC-NEG-03` | `negative` | Validate pure special symbols count as characters only, not words/keywords. | **PASSED** | `3.25s` |
| `TC-NEG-04` | `negative` | Validate stop-words-only input counts words/chars but leaves Keyword Density empty. | **PASSED** | `3.23s` |
| `TC-NEG-05` | `negative` | Validate repeated numbers and symbol noise do not enter Keyword Density. | **PASSED** | `1.07s` |
