"""Unit tests for JsonStorage — fast, no integration, tmp_path fixtures."""

import json
import threading
import time

import pytest

from storage_interface import JsonStorage


# ═══════════════════════════════════════════════════════════════
# _load edge cases
# ═══════════════════════════════════════════════════════════════

class TestLoad:
    """Tests for _load behaviour."""

    def test_load_missing_file_returns_empty_dict(self, tmp_path):
        """_load returns {} when the JSON file does not exist."""
        store = JsonStorage(path=str(tmp_path / "nonexistent.json"))
        assert store._load() == {}

    def test_load_empty_file_returns_empty_dict(self, tmp_path):
        """_load returns {} when the JSON file is empty (decode error)."""
        p = tmp_path / "ops.json"
        p.write_text("")
        store = JsonStorage(path=str(p))
        assert store._load() == {}

    def test_load_corrupt_json_returns_empty_dict(self, tmp_path):
        """_load returns {} when the file contains invalid JSON."""
        p = tmp_path / "ops.json"
        p.write_text("{not valid json at all !!!")
        store = JsonStorage(path=str(p))
        assert store._load() == {}

    def test_load_valid_json(self, tmp_path):
        """_load returns the parsed dict for a valid file."""
        p = tmp_path / "ops.json"
        data = {"tasks": [{"id": "t1", "title": "hello"}]}
        p.write_text(json.dumps(data))
        store = JsonStorage(path=str(p))
        assert store._load() == data


# ═══════════════════════════════════════════════════════════════
# CRUD — get
# ═══════════════════════════════════════════════════════════════

class TestGet:
    """Tests for JsonStorage.get."""

    def test_get_empty_collection(self, tmp_path):
        """get on a collection that doesn't exist returns []."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        assert store.get("no_such_collection") == []

    def test_get_all_items(self, tmp_path):
        """get without filters returns every item in the collection."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        id1 = store.put("punch", {"project": "A"})
        id2 = store.put("punch", {"project": "B"})
        items = store.get("punch")
        assert len(items) == 2
        ids = {i["id"] for i in items}
        assert ids == {id1, id2}

    def test_get_with_filters(self, tmp_path):
        """get with keyword filters returns only matching items."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        store.put("punch", {"project": "Alpha", "status": "open"})
        store.put("punch", {"project": "Beta", "status": "closed"})
        store.put("punch", {"project": "Alpha", "status": "closed"})

        matches = store.get("punch", project="Alpha")
        assert len(matches) == 2
        assert all(m["project"] == "Alpha" for m in matches)

        matches = store.get("punch", project="Alpha", status="open")
        assert len(matches) == 1
        assert matches[0]["status"] == "open"

    def test_get_filter_no_match(self, tmp_path):
        """get with filters that match nothing returns []."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        store.put("punch", {"project": "Alpha"})
        assert store.get("punch", project="Nope") == []


# ═══════════════════════════════════════════════════════════════
# CRUD — put
# ═══════════════════════════════════════════════════════════════

class TestPut:
    """Tests for JsonStorage.put."""

    def test_put_returns_id(self, tmp_path):
        """put returns a string id."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        item_id = store.put("punch", {"project": "Test"})
        assert isinstance(item_id, str)
        assert len(item_id) > 0

    def test_put_auto_generates_id_and_timestamp(self, tmp_path):
        """put stamps id and created_at when missing."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        item_id = store.put("punch", {"project": "Test"})
        items = store.get("punch")
        assert len(items) == 1
        item = items[0]
        assert item["id"] == item_id
        assert item["id"].startswith("punc-")       # collection[:4] + "-"
        assert "created_at" in item
        # created_at format: "YYYY-MM-DD HH:MM"
        time.strptime(item["created_at"], "%Y-%m-%d %H:%M")

    def test_put_preserves_existing_id_and_timestamp(self, tmp_path):
        """put does not overwrite an explicit id or created_at."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        item_id = store.put("punch", {
            "id": "custom-42",
            "created_at": "2024-01-01 12:00",
            "project": "Test",
        })
        assert item_id == "custom-42"
        items = store.get("punch")
        assert items[0]["id"] == "custom-42"
        assert items[0]["created_at"] == "2024-01-01 12:00"

    def test_put_does_not_mutate_caller_dict(self, tmp_path):
        """put takes a shallow copy so the caller's dict stays unchanged."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        original = {"project": "Test"}
        store.put("punch", original)
        assert "id" not in original
        assert "created_at" not in original


# ═══════════════════════════════════════════════════════════════
# CRUD — update
# ═══════════════════════════════════════════════════════════════

class TestUpdate:
    """Tests for JsonStorage.update."""

    def test_update_existing_item_returns_true(self, tmp_path):
        """update on an existing item returns True and persists changes."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        item_id = store.put("punch", {"project": "Old", "status": "open"})

        result = store.update("punch", item_id, {"status": "closed", "note": "done"})
        assert result is True

        items = store.get("punch")
        assert len(items) == 1
        assert items[0]["project"] == "Old"         # untouched
        assert items[0]["status"] == "closed"        # updated
        assert items[0]["note"] == "done"            # added

    def test_update_missing_item_returns_false(self, tmp_path):
        """update on a non-existent item returns False."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        result = store.update("punch", "nope-123", {"status": "closed"})
        assert result is False

    def test_update_missing_collection_returns_false(self, tmp_path):
        """update on a collection that doesn't exist returns False."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        result = store.update("no_such_coll", "any-id", {"x": 1})
        assert result is False


# ═══════════════════════════════════════════════════════════════
# CRUD — delete
# ═══════════════════════════════════════════════════════════════

class TestDelete:
    """Tests for JsonStorage.delete."""

    def test_delete_existing_item_returns_true(self, tmp_path):
        """delete removes the item and returns True."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        id1 = store.put("punch", {"project": "A"})
        id2 = store.put("punch", {"project": "B"})

        result = store.delete("punch", id1)
        assert result is True

        remaining = store.get("punch")
        assert len(remaining) == 1
        assert remaining[0]["id"] == id2

    def test_delete_missing_item_returns_false(self, tmp_path):
        """delete on a non-existent item returns False."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        store.put("punch", {"project": "A"})
        result = store.delete("punch", "nope-999")
        assert result is False

    def test_delete_missing_collection_returns_false(self, tmp_path):
        """delete on a collection that doesn't exist returns False."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        result = store.delete("no_such_coll", "any-id")
        assert result is False


# ═══════════════════════════════════════════════════════════════
# Thread safety
# ═══════════════════════════════════════════════════════════════

class TestThreadSafety:
    """Basic thread-safety tests for JsonStorage."""

    def test_concurrent_puts_no_data_loss(self, tmp_path):
        """Multiple threads inserting concurrently — no items lost."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        n_threads = 8
        n_items_per_thread = 25
        errors = []

        def worker(thread_idx):
            try:
                for j in range(n_items_per_thread):
                    store.put("punch", {"thread": thread_idx, "seq": j})
            except Exception as e:
                errors.append(str(e))

        threads = [
            threading.Thread(target=worker, args=(i,))
            for i in range(n_threads)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == [], f"Worker errors: {errors}"
        items = store.get("punch")
        assert len(items) == n_threads * n_items_per_thread

    def test_concurrent_reads_and_writes(self, tmp_path):
        """Concurrent readers and a writer don't corrupt data."""
        store = JsonStorage(path=str(tmp_path / "ops.json"))
        # Seed with some data
        for i in range(10):
            store.put("punch", {"seq": i})

        n_readers = 4
        n_reads = 50
        read_errors = []
        write_done = threading.Event()

        def reader():
            try:
                for _ in range(n_reads):
                    items = store.get("punch")
                    assert isinstance(items, list)
            except Exception as e:
                read_errors.append(str(e))

        def writer():
            try:
                for i in range(20):
                    store.put("punch", {"seq": 100 + i})
                write_done.set()
            except Exception as e:
                read_errors.append(str(e))

        threads = [threading.Thread(target=reader) for _ in range(n_readers)]
        threads.append(threading.Thread(target=writer))

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert read_errors == [], f"Errors: {read_errors}"
        assert write_done.is_set()
        items = store.get("punch")
        assert len(items) >= 10  # at least the seeded items survived


# ═══════════════════════════════════════════════════════════════
# Persistence
# ═══════════════════════════════════════════════════════════════

class TestPersistence:
    """Tests that data survives across JsonStorage instances."""

    def test_data_persists_across_instances(self, tmp_path):
        """Data written by one instance is readable by another."""
        p = str(tmp_path / "ops.json")
        store1 = JsonStorage(path=p)
        item_id = store1.put("punch", {"project": "Persist"})

        store2 = JsonStorage(path=p)
        items = store2.get("punch")
        assert len(items) == 1
        assert items[0]["id"] == item_id
        assert items[0]["project"] == "Persist"
