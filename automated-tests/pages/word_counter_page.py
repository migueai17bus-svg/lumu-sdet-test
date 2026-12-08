"""Page Object Model for https://wordcounter.net/ under default settings."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Pattern, Sequence

if TYPE_CHECKING:
    from playwright.sync_api import Locator, Page


_BADGE_PATTERN: Pattern[str] = re.compile(r"^\s*([\d,]+)\s*\((\d+)%\)\s*$")


@dataclass(frozen=True)
class KeywordItem:
    """Represents a single row in the Keyword Density (x1) panel."""

    word: str
    count: int
    percentage: int


def format_ui_number(value: int) -> str:
    """Format an integer with comma thousands separators as displayed by wordcounter.net."""
    if value < 0:
        raise ValueError("Count values must be non-negative integers.")
    return f"{value:,}"


def parse_keyword_badge(badge_text: str) -> tuple[int, int]:
    """Parse a Keyword Density badge string like ' 4 (40%)' or ' 1,200 (50%)'."""
    match = _BADGE_PATTERN.match(badge_text)
    if not match:
        raise ValueError(
            f"Unexpected Keyword Density badge format: {badge_text!r}. "
            "Expected '<count> (<pct>%)'."
        )
    return int(match.group(1).replace(",", "")), int(match.group(2))


def build_summary_counter_pattern(words: int, characters: int) -> Pattern[str]:
    """Build the regex matching wordcounter.net's top/footer summary banner.

    The site uses singular nouns when a count equals 1 (e.g., '1 word 1 character'),
    plural nouns otherwise, and comma thousands separators for counts >= 1,000
    (e.g., '600 words 5,099 characters').
    """
    formatted_words = re.escape(format_ui_number(words))
    formatted_chars = re.escape(format_ui_number(characters))
    word_label = "word" if words == 1 else "words"
    char_label = "character" if characters == 1 else "characters"
    return re.compile(
        rf"^\s*{formatted_words}\s+{word_label}\s+{formatted_chars}\s+{char_label}\s*$"
    )


class WordCounterPage:
    """Encapsulates interactions and assertions on https://wordcounter.net/.

    All interactions strictly preserve the website's default settings.
    """

    URL = "https://wordcounter.net/"

    # Verified DOM selectors
    EDITOR_SELECTOR = "textarea#box"
    TOP_COUNTER_SELECTOR = '#top_counter h1 span.counted[data-tr-detail="words_characters"]'
    FOOTER_COUNTER_SELECTOR = '.panel-footer h4 span.counted[data-tr-detail="words_characters"]'
    SIDEBAR_WORD_COUNT_SELECTOR = "#word_count"
    SIDEBAR_CHAR_COUNT_SELECTOR = "#character_count"
    KEYWORD_DENSITY_PANEL_SELECTOR = "#kwd-density"
    DEFAULT_X1_TAB_SELECTOR = "#consecutive-1-link"
    KEYWORD_ITEMS_SELECTOR = "#kwd-accordion-data a.list-group-item"
    EMPTY_KEYWORD_MSG_SELECTOR = "#kwd-accordion-data p.message_for_empty_panel"

    EMPTY_KEYWORD_MESSAGE = "Start typing your document to get a list of most used keywords"

    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    def editor(self) -> Locator:
        return self.page.locator(self.EDITOR_SELECTOR)

    @property
    def top_counter(self) -> Locator:
        return self.page.locator(self.TOP_COUNTER_SELECTOR)

    @property
    def footer_counter(self) -> Locator:
        return self.page.locator(self.FOOTER_COUNTER_SELECTOR)

    @property
    def sidebar_word_count(self) -> Locator:
        return self.page.locator(self.SIDEBAR_WORD_COUNT_SELECTOR)

    @property
    def sidebar_char_count(self) -> Locator:
        return self.page.locator(self.SIDEBAR_CHAR_COUNT_SELECTOR)

    @property
    def default_x1_tab(self) -> Locator:
        return self.page.locator(self.DEFAULT_X1_TAB_SELECTOR)

    @property
    def keyword_items(self) -> Locator:
        return self.page.locator(self.KEYWORD_ITEMS_SELECTOR)

    @property
    def empty_keyword_message(self) -> Locator:
        return self.page.locator(self.EMPTY_KEYWORD_MSG_SELECTOR)

    def open(self) -> None:
        """Navigate to https://wordcounter.net/ and verify default initial state."""
        from playwright.sync_api import expect

        self.page.goto(self.URL, wait_until="domcontentloaded")
        expect(self.editor).to_be_visible()
        self.assert_default_settings_active()

    def assert_default_settings_active(self) -> None:
        """Verify default Keyword Density settings are active without modifying anything."""
        from playwright.sync_api import expect

        expect(self.default_x1_tab).to_have_class(re.compile(r"\bactive_consecutive\b"))

    def enter_text(self, text: str) -> None:
        """Fill the main textarea editor with the given text."""
        self.editor.fill(text)

    def clear_text(self) -> None:
        """Clear all text from the main textarea editor."""
        self.editor.fill("")

    def assert_counts(self, expected_words: int, expected_characters: int) -> None:
        """Validate word and character counts across sidebar badges, top bar, and footer."""
        from playwright.sync_api import expect

        summary_pattern = build_summary_counter_pattern(expected_words, expected_characters)
        expect(self.sidebar_word_count).to_have_text(format_ui_number(expected_words))
        expect(self.sidebar_char_count).to_have_text(format_ui_number(expected_characters))
        expect(self.top_counter).to_have_text(summary_pattern)
        expect(self.footer_counter).to_have_text(summary_pattern)

    def assert_keyword_density_empty(self) -> None:
        """Validate that Keyword Density shows 0 keyword items and displays the empty prompt."""
        from playwright.sync_api import expect

        expect(self.keyword_items).to_have_count(0)
        expect(self.empty_keyword_message).to_be_visible()
        expect(self.empty_keyword_message).to_have_text(self.EMPTY_KEYWORD_MESSAGE)

    def assert_top_keywords(
        self,
        expected_keywords: Sequence[tuple[str, int]],
        *,
        exact_total_items: int | None = None,
    ) -> None:
        """Validate the top repeated keywords (up to Top 3) and their repetition counts.

        Args:
            expected_keywords: Ordered sequence of `(word, count)` tuples expected at the top
                of the Keyword Density (x1) panel. Pass an empty sequence to assert empty state.
            exact_total_items: Optional total number of items expected in Keyword Density
                (useful when fewer than 3 unique keywords exist in the input).
        """
        from playwright.sync_api import expect

        self.assert_default_settings_active()

        if not expected_keywords:
            self.assert_keyword_density_empty()
            return

        if exact_total_items is not None:
            expect(self.keyword_items).to_have_count(exact_total_items)

        for idx, (expected_word, expected_count) in enumerate(expected_keywords):
            row = self.keyword_items.nth(idx)
            formatted_count = re.escape(format_ui_number(expected_count))
            expect(row.locator("span.word")).to_have_text(expected_word)
            expect(row.locator("span.badge")).to_have_text(
                re.compile(rf"^\s*(?:{formatted_count}|{expected_count})\s*\(\d+%\)\s*$")
            )

    def get_keywords(self, limit: int | None = 3) -> list[KeywordItem]:
        """Read currently rendered Keyword Density rows into structured KeywordItem objects."""
        total = self.keyword_items.count()
        max_rows = total if limit is None else min(total, limit)
        results: list[KeywordItem] = []

        for idx in range(max_rows):
            row = self.keyword_items.nth(idx)
            word = row.locator("span.word").inner_text().strip()
            badge_raw = row.locator("span.badge").inner_text()
            count, percentage = parse_keyword_badge(badge_raw)
            results.append(KeywordItem(word=word, count=count, percentage=percentage))

        return results
