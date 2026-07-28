"""Integration tests for /api/blueprint — Digital Twin Assessment CRUD."""
import json
import urllib.request
import pytest

FACTORY = "http://localhost:3100"


@pytest.mark.integration
class TestBlueprintCrud:
    """POST /api/blueprint → GET verify → cleanup."""

    def test_save_and_retrieve(self):
        """POST a blueprint, GET it back, verify fields."""
        data = json.dumps({
            "companyName": "TestCo",
            "industry": "Construction",
            "companyDNA": {"owner": "Test Owner"},
            "projectCount": 5,
            "revenueRange": "1M-5M",
        }).encode()

        # POST — save
        req = urllib.request.Request(
            f"{FACTORY}/api/blueprint",
            data=data,
            headers={"Content-Type": "application/json"},
        )
        r = urllib.request.urlopen(req, timeout=5)
        d = json.loads(r.read())
        assert d.get("ok"), f"Save failed: {d}"
        bp_id = d["id"]
        assert bp_id.startswith("bp-"), f"Bad id format: {bp_id}"

        # GET — retrieve by id
        r2 = urllib.request.urlopen(
            f"{FACTORY}/api/blueprint?id={bp_id}", timeout=5
        )
        d2 = json.loads(r2.read())
        assert d2.get("ok"), f"Retrieve failed: {d2}"
        bp = d2["blueprint"]
        assert bp["companyName"] == "TestCo"
        assert bp["industry"] == "Construction"

        # Cleanup — delete via ops
        cleanup = json.dumps({
            "collection": "blueprints",
            "id": bp_id,
            "action": "delete",
        }).encode()
        req3 = urllib.request.Request(
            f"{FACTORY}/api/ops",
            data=cleanup,
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req3, timeout=5)

    def test_update_existing(self):
        """POST with same id updates, doesn't create duplicate."""
        data1 = json.dumps({
            "id": "bp-test-update-001",
            "companyName": "Before Update",
        }).encode()

        # First save
        req1 = urllib.request.Request(
            f"{FACTORY}/api/blueprint",
            data=data1,
            headers={"Content-Type": "application/json"},
        )
        r1 = urllib.request.urlopen(req1, timeout=5)
        d1 = json.loads(r1.read())
        assert d1["id"] == "bp-test-update-001"

        # Update with same id
        data2 = json.dumps({
            "id": "bp-test-update-001",
            "companyName": "After Update",
        }).encode()
        req2 = urllib.request.Request(
            f"{FACTORY}/api/blueprint",
            data=data2,
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req2, timeout=5)

        # Verify updated
        r3 = urllib.request.urlopen(
            f"{FACTORY}/api/blueprint?id=bp-test-update-001", timeout=5
        )
        d3 = json.loads(r3.read())
        assert d3["blueprint"]["companyName"] == "After Update"

        # Cleanup
        cleanup = json.dumps({
            "collection": "blueprints",
            "id": "bp-test-update-001",
            "action": "delete",
        }).encode()
        req4 = urllib.request.Request(
            f"{FACTORY}/api/ops",
            data=cleanup,
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(req4, timeout=5)

    def test_get_nonexistent_returns_404(self):
        """GET /api/blueprint?id=nonexistent returns 404."""
        import urllib.error
        try:
            urllib.request.urlopen(
                f"{FACTORY}/api/blueprint?id=nonexistent-bp-xyz", timeout=5
            )
            assert False, "Should have raised HTTPError"
        except urllib.error.HTTPError as e:
            assert e.code == 404

    def test_get_all_without_id(self):
        """GET /api/blueprint without id returns all blueprints."""
        r = urllib.request.urlopen(f"{FACTORY}/api/blueprint", timeout=5)
        d = json.loads(r.read())
        assert d.get("ok")
        assert isinstance(d.get("blueprints"), list)
        assert "count" in d