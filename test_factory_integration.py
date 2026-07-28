"""
Integration tests for AgentForce Factory mixin routing (end-to-end).

All tests hit the live server at localhost:3100 and verify the
mixin-routed endpoints work correctly.

Requires: factory_server.py running on port 3100.
"""

import json
import urllib.request
import urllib.error

import pytest

FACTORY = "http://localhost:3100"

HEALTH_KEYS = [
    "status",
    "model",
    "voice",
    "uptime_h",
    "factory_ready",
    "agents_deployed",
]


# ═══════════════════════════════════════════════════════════════
# INTEGRATION TESTS
# ═══════════════════════════════════════════════════════════════


@pytest.mark.integration
def test_subs_endpoint():
    """GET /api/subs returns subcontractor directory with expected shape."""
    r = urllib.request.urlopen(f"{FACTORY}/api/subs", timeout=5)
    assert r.status == 200
    d = json.loads(r.read())

    assert "subs" in d, "Response missing 'subs' key"
    assert "count" in d, "Response missing 'count' key"
    assert isinstance(d["subs"], list), "'subs' is not a list"
    assert d["count"] == len(d["subs"]), "count mismatch"

    # Verify sub objects have expected fields when data exists
    if d["subs"]:
        sub = d["subs"][0]
        assert "name" in sub, "Sub missing 'name'"
        assert "trade" in sub, "Sub missing 'trade'"


@pytest.mark.integration
def test_workspaces_endpoint():
    """GET /api/workspaces returns workspaces list with expected shape."""
    r = urllib.request.urlopen(f"{FACTORY}/api/workspaces", timeout=5)
    assert r.status == 200
    d = json.loads(r.read())

    assert "workspaces" in d, "Response missing 'workspaces' key"
    assert isinstance(d["workspaces"], list), "'workspaces' is not a list"

    # Verify each workspace has required fields
    for ws in d["workspaces"]:
        assert "id" in ws, f"Workspace missing 'id': {ws}"
        assert "name" in ws, f"Workspace missing 'name': {ws}"
        assert "status" in ws, f"Workspace missing 'status': {ws}"


@pytest.mark.integration
def test_portal_health():
    """GET /api/health returns all expected fields with correct types."""
    r = urllib.request.urlopen(f"{FACTORY}/api/health", timeout=5)
    assert r.status == 200
    d = json.loads(r.read())

    # All required keys present
    for key in HEALTH_KEYS:
        assert key in d, f"Health response missing key: {key}"

    # Validate types
    assert d["status"] == "online", f"Expected status='online', got '{d['status']}'"
    assert isinstance(d["model"], str) and len(d["model"]) > 0, "Invalid model"
    assert isinstance(d["voice"], str) and len(d["voice"]) > 0, "Invalid voice"
    assert isinstance(d["uptime_h"], (int, float)), "uptime_h is not numeric"
    assert d["factory_ready"] is True, "factory_ready is not True"
    assert isinstance(d["agents_deployed"], int), "agents_deployed is not int"


@pytest.mark.integration
def test_upload_endpoint():
    """GET / (root) returns an HTML page, not a 404."""
    r = urllib.request.urlopen(f"{FACTORY}/", timeout=5)
    assert r.status == 200

    content_type = r.getheader("Content-Type", "")
    assert "text/html" in content_type, (
        f"Expected text/html, got '{content_type}'"
    )

    body = r.read().decode("utf-8", errors="replace")
    assert "<html" in body.lower() or "<!doctype" in body.lower(), (
        "Response doesn't look like HTML"
    )

    # Should NOT be a 404 error page
    assert "404" not in body[:200], "Root returned a 404 page"


@pytest.mark.integration
def test_estimate_endpoint():
    """GET /api/workspace/{wid}/estimate returns estimate section data."""
    # First, discover a workspace that actually exists
    r = urllib.request.urlopen(f"{FACTORY}/api/workspaces", timeout=5)
    workspaces = json.loads(r.read())["workspaces"]
    assert len(workspaces) > 0, "No workspaces available to test estimate"

    wid = workspaces[0]["id"]

    # Hit the estimate endpoint
    r2 = urllib.request.urlopen(
        f"{FACTORY}/api/workspace/{wid}/estimate", timeout=5
    )
    assert r2.status == 200
    d = json.loads(r2.read())

    assert "estimate" in d, "Response missing 'estimate' key"
    assert isinstance(d["estimate"], dict), "'estimate' is not a dict"

    # Verify each estimate section has a data key
    for section_name, section_data in d["estimate"].items():
        assert section_data is not None, (
            f"Estimate section '{section_name}' payload is None"
        )
