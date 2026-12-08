"""End-to-end automated test suite for https://wordcounter.net/ (default settings).

Covers:
  - Happy Paths (@pytest.mark.happy_path)
  - Boundary Conditions (@pytest.mark.boundary)
  - Negative Test Cases (@pytest.mark.negative)

Validates across every scenario:
  1. # of words
  2. # of characters
  3. Top 3 most repeated words and their repetition counts (Keyword Density x1)
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from pages.word_counter_page import WordCounterPage


# ============================================================================
# 1. HAPPY PATH TEST CASES
# ============================================================================


@pytest.mark.happy_path
def test_hp_01_standard_text_with_distinct_top_three_keywords(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-HP-01: Validate words, characters, and distinct Top 3 keywords on standard text."""
    sample_text = (
        "cybersecurity threat detection cybersecurity threat "
        "cybersecurity analysis threat cybersecurity detection"
    )

    word_counter_page.enter_text(sample_text)

    word_counter_page.assert_counts(expected_words=10, expected_characters=105)
    word_counter_page.assert_top_keywords(
        [
            ("cybersecurity", 4),
            ("threat", 3),
            ("detection", 2),
        ]
    )


@pytest.mark.happy_path
def test_hp_02_multiline_text_with_default_stop_word_filtering(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-HP-02: Validate multi-line paragraph counts and default stop-word exclusion."""
    sample_text = (
        "lumu lumu lumu lumu lumu illuminates illuminates attacks and adversaries\n"
        "lumu illuminates all attacks and adversaries"
    )

    word_counter_page.enter_text(sample_text)

    # Line break '\n' is excluded from character count (72 + 44 = 116); 'and' is counted
    # in total words (16) but filtered out of Keyword Density under default settings.
    word_counter_page.assert_counts(expected_words=16, expected_characters=116)
    word_counter_page.assert_top_keywords(
        [
            ("lumu", 6),
            ("illuminates", 3),
            ("attacks", 2),
        ]
    )


@pytest.mark.happy_path
def test_hp_03_case_insensitivity_and_punctuation_normalization(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-HP-03: Validate mixed-case and punctuated words normalize in Keyword Density."""
    sample_text = (
        "Security, SECURITY! security. Security? "
        "Threat! threat; THREAT: Alert, ALERT."
    )

    word_counter_page.enter_text(sample_text)

    word_counter_page.assert_counts(expected_words=9, expected_characters=77)
    word_counter_page.assert_top_keywords(
        [
            ("security", 4),
            ("threat", 3),
            ("alert", 2),
        ],
        exact_total_items=3,
    )


@pytest.mark.happy_path
def test_hp_04_dynamic_recalculation_when_replacing_text(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-HP-04: Validate live reactive update of words, characters, and Top 3 on edit."""
    initial_text = "lumu lumu attacks"
    updated_text = "cybersecurity threat detection cybersecurity threat cybersecurity"

    word_counter_page.enter_text(initial_text)
    word_counter_page.assert_counts(expected_words=3, expected_characters=17)
    word_counter_page.assert_top_keywords(
        [("lumu", 2), ("attacks", 1)],
        exact_total_items=2,
    )

    word_counter_page.enter_text(updated_text)
    word_counter_page.assert_counts(expected_words=6, expected_characters=65)
    word_counter_page.assert_top_keywords(
        [
            ("cybersecurity", 3),
            ("threat", 2),
            ("detection", 1),
        ],
        exact_total_items=3,
    )


@pytest.mark.happy_path
def test_hp_05_hyphenated_compound_words_counted_as_single_keywords(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-HP-05: Validate hyphenated compound words remain intact in counts and Top 3."""
    sample_text = "zero-trust zero-trust zero-trust test-case test-case cyber-defense"

    word_counter_page.enter_text(sample_text)

    word_counter_page.assert_counts(expected_words=6, expected_characters=66)
    word_counter_page.assert_top_keywords(
        [
            ("zero-trust", 3),
            ("test-case", 2),
            ("cyber-defense", 1),
        ],
        exact_total_items=3,
    )


# ============================================================================
# 2. BOUNDARY CONDITION TEST CASES
# ============================================================================


@pytest.mark.boundary
def test_bc_01_empty_editor_initial_and_after_clearing(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-BC-01: Validate zero-state boundary on initial load and after clearing text."""
    # Verify initial default empty state
    word_counter_page.assert_counts(expected_words=0, expected_characters=0)
    word_counter_page.assert_keyword_density_empty()

    # Populate and clear back to empty boundary
    word_counter_page.enter_text("lumu illuminates adversaries")
    word_counter_page.assert_counts(expected_words=3, expected_characters=28)

    word_counter_page.clear_text()
    word_counter_page.assert_counts(expected_words=0, expected_characters=0)
    word_counter_page.assert_keyword_density_empty()


@pytest.mark.boundary
def test_bc_02_single_character_and_single_word_singular_labels(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-BC-02: Validate minimum non-empty boundary (1 word / 1 character singular labels)."""
    # Single-letter stop word 'a' -> 1 word, 1 character, filtered from Keyword Density
    word_counter_page.enter_text("a")
    word_counter_page.assert_counts(expected_words=1, expected_characters=1)
    word_counter_page.assert_keyword_density_empty()

    # Single non-stop word 'hello' -> 1 word, 5 characters, 1 item in Keyword Density
    word_counter_page.enter_text("hello")
    word_counter_page.assert_counts(expected_words=1, expected_characters=5)
    word_counter_page.assert_top_keywords([("hello", 1)], exact_total_items=1)


@pytest.mark.boundary
def test_bc_03_fewer_than_three_unique_keywords(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-BC-03: Validate Keyword Density when fewer than 3 unique keywords exist."""
    word_counter_page.enter_text("alpha alpha beta")

    word_counter_page.assert_counts(expected_words=3, expected_characters=16)
    word_counter_page.assert_top_keywords(
        [
            ("alpha", 2),
            ("beta", 1),
        ],
        exact_total_items=2,
    )


@pytest.mark.boundary
def test_bc_04_tied_frequencies_in_top_three_keywords(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-BC-04: Validate tie-breaking order when Top 3 keywords have equal repetitions."""
    sample_text = "apple apple banana banana cherry cherry date"

    word_counter_page.enter_text(sample_text)

    word_counter_page.assert_counts(expected_words=7, expected_characters=44)
    word_counter_page.assert_top_keywords(
        [
            ("apple", 2),
            ("banana", 2),
            ("cherry", 2),
        ],
        exact_total_items=4,
    )


@pytest.mark.boundary
def test_bc_05_large_document_high_volume_counts(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-BC-05: Validate high-volume 600-word payload accuracy across counters and Top 3."""
    # 300*'malware' (2100) + 200*'phishing' (1600) + 100*'firewall' (800) + 599 spaces = 5099 chars
    tokens = (["malware"] * 300) + (["phishing"] * 200) + (["firewall"] * 100)
    large_payload = " ".join(tokens)

    word_counter_page.enter_text(large_payload)

    word_counter_page.assert_counts(expected_words=600, expected_characters=5099)
    word_counter_page.assert_top_keywords(
        [
            ("malware", 300),
            ("phishing", 200),
            ("firewall", 100),
        ],
        exact_total_items=3,
    )


# ============================================================================
# 3. NEGATIVE & SPECIAL INPUT TEST CASES
# ============================================================================


@pytest.mark.negative
def test_neg_01_spaces_only_input_reports_zero_words(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-NEG-01: Validate spaces-only input counts characters but 0 words and 0 keywords."""
    word_counter_page.enter_text("     ")

    word_counter_page.assert_counts(expected_words=0, expected_characters=5)
    word_counter_page.assert_keyword_density_empty()


@pytest.mark.negative
def test_neg_02_newlines_only_input_reports_zero_words_and_characters(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-NEG-02: Validate line-breaks-only input does not inflate words or characters."""
    word_counter_page.enter_text("\n\n\n")

    word_counter_page.assert_counts(expected_words=0, expected_characters=0)
    word_counter_page.assert_keyword_density_empty()


@pytest.mark.negative
def test_neg_03_special_symbols_only_input_rejected_as_words(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-NEG-03: Validate pure special symbols count as characters only, not words/keywords."""
    word_counter_page.enter_text("@#$% @#$%")

    word_counter_page.assert_counts(expected_words=0, expected_characters=9)
    word_counter_page.assert_keyword_density_empty()


@pytest.mark.negative
def test_neg_04_stop_words_only_input_yields_empty_keyword_density(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-NEG-04: Validate stop-words-only input counts words/chars but leaves Keyword Density empty."""
    stop_words_only = "the and or but in on at to for of with"

    word_counter_page.enter_text(stop_words_only)

    word_counter_page.assert_counts(expected_words=11, expected_characters=38)
    word_counter_page.assert_keyword_density_empty()


@pytest.mark.negative
def test_neg_05_repeated_numbers_and_symbols_do_not_pollute_keyword_density(
    word_counter_page: WordCounterPage,
) -> None:
    """TC-NEG-05: Validate repeated numbers and symbol noise do not enter Keyword Density."""
    mixed_noise_input = "123 123 123 @#$% test-case test-case 456"

    word_counter_page.enter_text(mixed_noise_input)

    # '123' (x3), 'test-case' (x2), '456' (x1) = 6 words; '@#$%' excluded from word count.
    # Numbers and symbols are excluded from Keyword Density, leaving only 'test-case'.
    word_counter_page.assert_counts(expected_words=6, expected_characters=40)
    word_counter_page.assert_top_keywords(
        [("test-case", 2)],
        exact_total_items=1,
    )
