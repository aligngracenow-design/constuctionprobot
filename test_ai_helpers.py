"""Unit tests for _parse_ai_json, extract_location, and _extract_or_key."""

import pytest

from factory.factory_ai_mixin import AIMixin
from bot_photo_intel import extract_location


# ──────────────────────────────────────────────────────────────────────
# _parse_ai_json  (5 unit tests)
# ──────────────────────────────────────────────────────────────────────

class TestParseAiJson:
    """Tests for AIMixin._parse_ai_json(raw_reply, fallback)."""

    def test_valid_json_in_text(self):
        """Plain JSON object inside surrounding text is extracted."""
        raw = 'Here is the result: {"foo": "bar", "num": 42} and more text'
        result = AIMixin._parse_ai_json(raw, fallback={})
        assert result == {"foo": "bar", "num": 42}

    def test_json_with_markdown_fence(self):
        """JSON wrapped in markdown code fences is still extracted."""
        raw = '```json\n{"key": "value"}\n```'
        result = AIMixin._parse_ai_json(raw, fallback={})
        assert result == {"key": "value"}

    def test_invalid_json_returns_fallback(self):
        """Broken / non-JSON content returns the fallback."""
        fallback = {"error": "parse failed"}
        result = AIMixin._parse_ai_json('not json at all {unquoted}', fallback)
        assert result is fallback

    def test_empty_string_returns_fallback(self):
        """Empty input string returns the fallback."""
        fallback = {"default": True}
        result = AIMixin._parse_ai_json('', fallback)
        assert result is fallback

    def test_nested_objects(self):
        """Deeply nested JSON objects are correctly parsed."""
        raw = 'Output: {"outer": {"inner": [1, 2, 3], "deep": {"a": 1}}}'
        result = AIMixin._parse_ai_json(raw, fallback={})
        assert result == {"outer": {"inner": [1, 2, 3], "deep": {"a": 1}}}


# ──────────────────────────────────────────────────────────────────────
# extract_location  (6 unit tests)
# ──────────────────────────────────────────────────────────────────────

class TestExtractLocation:
    """Tests for extract_location(description, caption)."""

    def test_at_the_kitchen(self):
        """'at the kitchen' via pattern 2 — extracts 'the kitchen'."""
        assert extract_location("at the kitchen area") == "the kitchen"

    def test_in_the_bathroom(self):
        """'in the bathroom' via pattern 2 — extracts 'the bathroom'."""
        assert extract_location("found leak", "in the bathroom near sink") == "the bathroom"

    def test_location_prefix_basement(self):
        """Explicit 'Location: Basement' prefix is extracted."""
        assert extract_location("Location: Basement. Needs inspection.") == "Basement"

    def test_parenthesised_roof(self):
        """Parenthesised location '(roof)' is extracted."""
        assert extract_location("Image shows damage (roof) after storm") == "roof"

    def test_suite_number(self):
        """Suite number pattern is matched."""
        assert extract_location("Spotted in suite 200, west wing") == "suite 200"

    def test_no_location_found_default(self):
        """When no pattern matches, the default placeholder is returned."""
        assert extract_location("Nothing useful here", "still nothing") == "Site (location TBD)"


# ──────────────────────────────────────────────────────────────────────
# _extract_or_key  (1 integration test)
# ──────────────────────────────────────────────────────────────────────

@pytest.mark.integration
class TestExtractOrKey:
    """Integration test: reads the real factory_server.py for the OR_KEY."""

    def test_extract_or_key_returns_nonempty(self):
        """_extract_or_key should return a non-empty string from the real file."""
        key = AIMixin._extract_or_key()
        assert isinstance(key, str), "must return a string"
        assert len(key) > 0, "OR_KEY should not be empty"
