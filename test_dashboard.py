"""Integration tests for /api/dashboard — covers both MURVIS and live construction dashboards."""
import json
import urllib.request
import pytest

FACTORY = "http://localhost:3100"


@pytest.mark.integration
class TestDashboardMURVIS:
    """GET /api/dashboard returns the MURVIS mission-control dashboard."""

    def test_dashboard_returns_expected_structure(self):
        r = urllib.request.urlopen(f"{FACTORY}/api/dashboard", timeout=5)
        assert r.status == 200
        d = json.loads(r.read())

        assert "kpis" in d, f"kpis missing: {list(d.keys())}"
        kpis = d["kpis"]
        assert isinstance(kpis.get("agents_online"), int)
        assert isinstance(kpis.get("revenue_mrr"), (int, float))
        assert isinstance(kpis.get("uptime_h"), (int, float))

        assert isinstance(d.get("businesses"), list)
        assert isinstance(d.get("projects"), list)
        assert isinstance(d.get("recent_activity"), list)

    def test_dashboard_businesses_have_required_fields(self):
        r = urllib.request.urlopen(f"{FACTORY}/api/dashboard", timeout=5)
        d = json.loads(r.read())
        businesses = d["businesses"]

        for b in businesses:
            assert "name" in b
            assert "agent_count" in b
            assert isinstance(b.get("monthly_revenue"), (int, float))

    def test_dashboard_projects_are_complete(self):
        r = urllib.request.urlopen(f"{FACTORY}/api/dashboard", timeout=5)
        d = json.loads(r.read())
        projects = d["projects"]

        for p in projects:
            assert "id" in p
            assert "name" in p
            assert "emoji" in p
            assert "status" in p


@pytest.mark.integration
class TestDashboardLive:
    """GET /api/dashboard/live returns the construction dashboard."""

    def test_live_dashboard_returns_expected_structure(self):
        r = urllib.request.urlopen(f"{FACTORY}/api/dashboard/live", timeout=5)
        assert r.status == 200
        d = json.loads(r.read())

        assert isinstance(d.get("risk_score"), int), f"risk_score missing: {list(d.keys())[:5]}"
        assert "open_items" in d
        assert "money_at_risk" in d
        assert "recent_events" in d
        assert isinstance(d["recent_events"], list)

    def test_live_dashboard_open_items_categories(self):
        r = urllib.request.urlopen(f"{FACTORY}/api/dashboard/live", timeout=5)
        d = json.loads(r.read())
        oi = d["open_items"]

        for cat in ("incidents", "issues", "punch", "rfis", "blocks", "cos", "events"):
            assert cat in oi, f"Missing: {cat}"
            assert isinstance(oi[cat], int)

    def test_live_dashboard_with_project_filter(self):
        r = urllib.request.urlopen(
            f"{FACTORY}/api/dashboard/live?project=pytest-nonexistent-xyz", timeout=5
        )
        d = json.loads(r.read())
        assert d["risk_score"] == 0
        assert d["open_items"]["incidents"] == 0
        assert len(d["recent_events"]) == 0