"""Unit + integration tests for EventBusMixin (factory_event_bus.py)."""
import json
import urllib.request
import urllib.error
from unittest.mock import MagicMock
import pytest

from factory.factory_event_bus import EventBusMixin

FACTORY = "http://localhost:3100"


# ═══════════════════════════════════════════════════════════════
# UNIT TESTS — _validate_event
# ═══════════════════════════════════════════════════════════════

class TestValidateEvent:
    """Unit tests for EventBusMixin._validate_event (pure logic, no I/O)."""

    # -- helpers --------------------------------------------------
    @staticmethod
    def _valid_event(**overrides):
        """Return a minimally valid event dict, overridable per field."""
        base = {
            "project": "test-proj",
            "type": "task",
            "source": "manual",
            "title": "Test event",
        }
        base.update(overrides)
        return base

    # -- 1. valid event -------------------------------------------
    def test_valid_event_returns_empty_errors(self):
        """A complete, well-formed event yields zero errors."""
        errors = EventBusMixin._validate_event(self._valid_event())
        assert errors == [], f"Expected no errors, got: {errors}"

    def test_valid_event_with_optional_priority(self):
        """Priority is optional; a valid event with priority passes."""
        errors = EventBusMixin._validate_event(
            self._valid_event(priority="medium")
        )
        assert errors == []

    # -- 2. missing required fields -------------------------------
    def test_missing_required_fields(self):
        """Each of project/type/source/title is required — 
        dropping them should produce an error per missing field."""
        errors = EventBusMixin._validate_event({})
        assert len(errors) == 4, f"Expected 4 errors, got {len(errors)}: {errors}"
        for field in ("project", "type", "source", "title"):
            assert any(
                f"missing required field: {field}" in e for e in errors
            ), f"Missing error for '{field}' in {errors}"

    # -- 3. invalid type ------------------------------------------
    def test_invalid_type(self):
        """A type not in _VALID_TYPES returns an error."""
        errors = EventBusMixin._validate_event(
            self._valid_event(type="bogus_type")
        )
        assert len(errors) == 1
        assert "invalid type" in errors[0]
        assert "bogus_type" in errors[0]

    # -- 4. invalid source ----------------------------------------
    def test_invalid_source(self):
        """A source not in _VALID_SOURCES returns an error."""
        errors = EventBusMixin._validate_event(
            self._valid_event(source="carrier_pigeon")
        )
        assert len(errors) == 1
        assert "invalid source" in errors[0]
        assert "carrier_pigeon" in errors[0]

    # -- 5. invalid priority --------------------------------------
    def test_invalid_priority(self):
        """A priority not in _VALID_PRIORITIES returns an error."""
        errors = EventBusMixin._validate_event(
            self._valid_event(priority="super_critical")
        )
        assert len(errors) == 1
        assert "invalid priority" in errors[0]
        assert "super_critical" in errors[0]

    # -- 6. non-dict input ----------------------------------------
    @pytest.mark.parametrize("bad_input", [
        None,
        "a string",
        42,
        ["list"],
        True,
    ])
    def test_non_dict_input(self, bad_input):
        """Non-dict input returns a single 'event must be a dict' error."""
        errors = EventBusMixin._validate_event(bad_input)
        assert errors == ["event must be a dict"]


# ═══════════════════════════════════════════════════════════════
# INTEGRATION TESTS (require running server on localhost:3100)
# ═══════════════════════════════════════════════════════════════

@pytest.mark.integration
def test_event_bus_post_and_get():
    """POST /api/events → verify GET shows the event, then cleanup."""
    # -- POST: create an event ------------------------------------
    payload = {
        "project": "pytest-eventbus",
        "type": "task",
        "source": "manual",
        "title": "Integration test event",
        "priority": "high",
        "meta": {"test": True},
    }
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{FACTORY}/api/events",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    r = urllib.request.urlopen(req, timeout=10)
    assert r.status == 200, f"POST /api/events returned {r.status}"
    d = json.loads(r.read())
    assert d.get("ok"), f"POST failed: {d}"
    event_id = d.get("id")
    assert event_id and event_id.startswith("evt-"), f"Bad event id: {event_id}"

    # -- GET: verify the event appears in the feed -----------------
    r2 = urllib.request.urlopen(
        f"{FACTORY}/api/events?project=pytest-eventbus", timeout=10
    )
    assert r2.status == 200
    d2 = json.loads(r2.read())
    events = d2.get("events", [])
    assert isinstance(events, list)
    match = [e for e in events if e.get("id") == event_id]
    assert len(match) == 1, f"Event {event_id} not found in GET: {events}"
    stored = match[0]
    assert stored["project"] == "pytest-eventbus"
    assert stored["type"] == "task"
    assert stored["source"] == "manual"
    assert stored["title"] == "Integration test event"
    assert stored["priority"] == "high"

    # -- CLEANUP: delete via ops endpoint -------------------------
    body3 = json.dumps({
        "collection": "events",
        "id": event_id,
        "action": "delete",
    }).encode()
    req3 = urllib.request.Request(
        f"{FACTORY}/api/ops",
        data=body3,
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req3, timeout=10)

    # -- VERIFY deletion -------------------------------------------
    r4 = urllib.request.urlopen(
        f"{FACTORY}/api/events?project=pytest-eventbus", timeout=10
    )
    d4 = json.loads(r4.read())
    remaining = [e for e in d4.get("events", []) if e.get("id") == event_id]
    assert len(remaining) == 0, f"Event {event_id} was not deleted"


@pytest.mark.integration
def test_event_bus_post_validation_error():
    """POST /api/events with missing fields returns 400 + errors list."""
    payload = {"project": "pytest-eventbus"}  # missing type, source, title
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{FACTORY}/api/events",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    try:
        urllib.request.urlopen(req, timeout=10)
        assert False, "Expected HTTPError for 400 response"
    except urllib.error.HTTPError as e:
        assert e.code == 400
        d = json.loads(e.read())
        assert d.get("ok") is False
        errors = d.get("errors", [])
        assert len(errors) >= 3  # missing type, source, title


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
