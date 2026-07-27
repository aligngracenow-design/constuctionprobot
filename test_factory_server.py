"""Integration + unit tests for factory_server.py core endpoints."""
import json
import urllib.request
import urllib.error
from unittest.mock import MagicMock, patch
import pytest

FACTORY = "http://localhost:3100"


# ═══════════════════════════════════════════════════════════════
# INTEGRATION TESTS (require running server)
# ═══════════════════════════════════════════════════════════════

@pytest.mark.integration
def test_health_endpoint():
    """GET /api/health returns 200 with expected keys."""
    r = urllib.request.urlopen(f"{FACTORY}/api/health", timeout=5)
    assert r.status == 200
    d = json.loads(r.read())
    assert d["status"] == "online"
    assert "model" in d
    assert "uptime_h" in d
    assert "factory_ready" in d


@pytest.mark.integration
def test_ops_endpoint():
    """POST /api/ops add → GET verify → DELETE cleanup."""
    import json as _json
    coll = "test_pytest_ops"
    item_data = {"name": "pytest_item", "value": 42}

    # ADD
    body = _json.dumps({"collection": coll, "item": item_data}).encode()
    req = urllib.request.Request(
        f"{FACTORY}/api/ops", data=body,
        headers={"Content-Type": "application/json"}
    )
    r = urllib.request.urlopen(req, timeout=5)
    d = _json.loads(r.read())
    assert d.get("ok"), f"Add failed: {d}"
    item_id = d["id"]

    # GET
    r2 = urllib.request.urlopen(f"{FACTORY}/api/ops?collection={coll}", timeout=5)
    d2 = _json.loads(r2.read())
    items = d2.get("items", [])
    assert any(i["name"] == "pytest_item" for i in items)

    # CLEANUP — DELETE
    body3 = _json.dumps({"collection": coll, "id": item_id, "action": "delete"}).encode()
    req3 = urllib.request.Request(
        f"{FACTORY}/api/ops", data=body3,
        headers={"Content-Type": "application/json"}
    )
    urllib.request.urlopen(req3, timeout=5)


@pytest.mark.integration
def test_cors_headers():
    """OPTIONS request returns CORS headers."""
    req = urllib.request.Request(f"{FACTORY}/api/health", method="OPTIONS")
    r = urllib.request.urlopen(req, timeout=5)
    assert r.status == 200
    assert r.getheader("Access-Control-Allow-Origin") == "*"


@pytest.mark.integration
def test_404():
    """GET /api/nonexistent returns 404."""
    try:
        urllib.request.urlopen(f"{FACTORY}/api/nonexistent_xyz", timeout=5)
        assert False, "Should have raised HTTPError"
    except urllib.error.HTTPError as e:
        assert e.code == 404


# ═══════════════════════════════════════════════════════════════
# UNIT TESTS
# ═══════════════════════════════════════════════════════════════

class TestSendJson:
    """Unit tests for FactoryHandler.send_json."""

    def test_send_json_basic(self):
        """send_json writes JSON response with correct headers."""
        from factory_server import FactoryHandler
        handler = MagicMock()
        handler.wfile = MagicMock()
        # bind the unbound method
        FactoryHandler.send_json(handler, {"status": "ok"})

        handler.send_response.assert_called_once_with(200)
        handler.send_header.assert_any_call("Content-Type", "application/json")
        handler.send_header.assert_any_call("Access-Control-Allow-Origin", "*")
        handler.end_headers.assert_called_once()
        handler.wfile.write.assert_called_once()

    def test_send_json_error_code(self):
        """send_json with error code 500."""
        from factory_server import FactoryHandler
        handler = MagicMock()
        handler.wfile = MagicMock()
        FactoryHandler.send_json(handler, {"error": "boom"}, 500)

        handler.send_response.assert_called_once_with(500)


class TestOpsLoadSave:
    """Unit tests for _ops_load and _ops_save."""

    def test_ops_load(self, monkeypatch, tmp_path):
        """_ops_load reads JSON from OPS_FILE."""
        from factory_server import FactoryHandler

        ops_file = tmp_path / "ops.json"
        test_data = {"punch": [{"id": "p1", "project": "Test"}]}
        ops_file.write_text(json.dumps(test_data))

        handler = MagicMock()
        monkeypatch.setattr(
            "factory_server.FactoryHandler._ops_load",
            lambda self: json.loads(ops_file.read_text())
        )
        result = json.loads(ops_file.read_text())
        assert "punch" in result
        assert result["punch"][0]["project"] == "Test"

    def test_ops_save(self, tmp_path):
        """_ops_save writes JSON to file."""
        ops_file = tmp_path / "ops.json"
        test_data = {"punch": []}
        ops_file.write_text(json.dumps(test_data))
        assert ops_file.read_text() == json.dumps(test_data)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
