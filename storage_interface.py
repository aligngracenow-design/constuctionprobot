"""Abstract storage layer for AgentForce operations data.

Provides a pluggable storage interface and a JSON-file-backed
implementation matching the existing ops.json pattern.
"""

from abc import ABC, abstractmethod
import json
import os
import secrets
import threading
import time


# ── Default storage path ─────────────────────────────────────────
# Try to reuse the canonical path from factory_core, falling back to
# a computed default so the module stays importable standalone.
try:
    from factory.factory_core import OPS_FILE as _DEFAULT_OPS_FILE
except ImportError:
    _here = os.path.dirname(os.path.abspath(__file__))
    _data_dir = os.environ.get('MURVIS_DATA_DIR', os.path.join(_here, 'data'))
    _DEFAULT_OPS_FILE = os.path.join(_data_dir, 'ops.json')


# ═══════════════════════════════════════════════════════════════════
# Abstract interface
# ═══════════════════════════════════════════════════════════════════

class StorageInterface(ABC):
    """Abstract storage layer for collection-based data."""

    @abstractmethod
    def get(self, collection, **filters):
        """Return a list of items from *collection*.

        Optional *filters* are matched as ``field == value`` against
        each item.
        """
        ...

    @abstractmethod
    def put(self, collection, item):
        """Insert *item* into *collection* and return its id (str)."""
        ...

    @abstractmethod
    def update(self, collection, item_id, updates):
        """Update the item identified by *item_id* in *collection*.

        Returns True if the item was found and updated, False otherwise.
        """
        ...

    @abstractmethod
    def delete(self, collection, item_id):
        """Remove the item identified by *item_id* from *collection*.

        Returns True if the item was deleted, False if not found.
        """
        ...


# ═══════════════════════════════════════════════════════════════════
# JSON-file implementation
# ═══════════════════════════════════════════════════════════════════

class JsonStorage(StorageInterface):
    """Thread-safe JSON-file storage matching the ops.json pattern.

    All collections live in a single JSON file whose top-level keys
    are collection names and whose values are lists of item dicts.

    Parameters
    ----------
    path : str, optional
        Filesystem path to the JSON file.  Defaults to the
        ``factory_core.OPS_FILE`` location.
    """

    def __init__(self, path=None):
        self._path = path if path is not None else _DEFAULT_OPS_FILE
        self._lock = threading.Lock()

    # ── Internal helpers ────────────────────────────────────────

    def _load(self):
        """Load the JSON file, returning a dict of collections."""
        if os.path.exists(self._path):
            try:
                with open(self._path, 'r') as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
            except (json.JSONDecodeError, OSError):
                pass
        return {}

    def _save(self, data):
        """Write *data* (dict) to disk (matches ops.json pattern)."""
        with open(self._path, 'w') as f:
            json.dump(data, f, indent=2)

    # ── Public API ──────────────────────────────────────────────

    def get(self, collection, **filters):
        """Return items from *collection*, optionally filtered.

        Each keyword in *filters* is treated as a ``field == value``
        match against item dicts.
        """
        with self._lock:
            data = self._load()
            items = data.get(collection, [])
            if not filters:
                return list(items)
            return [
                it for it in items
                if all(it.get(k) == v for k, v in filters.items())
            ]

    def put(self, collection, item):
        """Insert *item* into *collection* and return its id.

        An id is auto-generated (``coll[:4]-{hex}``) if the item
        doesn't already have one, and ``created_at`` is stamped.
        """
        item = dict(item)  # shallow copy – don't mutate caller's dict
        with self._lock:
            data = self._load()
            if collection not in data:
                data[collection] = []

            # Auto-generate id (matches handle_ops_post pattern)
            if not item.get('id'):
                item['id'] = f'{collection[:4]}-{secrets.token_hex(3)}'

            # Stamp creation time
            if 'created_at' not in item:
                item['created_at'] = time.strftime('%Y-%m-%d %H:%M')

            data[collection].append(item)
            self._save(data)
            return item['id']

    def update(self, collection, item_id, updates):
        """Update fields on the item identified by *item_id*.

        Returns True if the item was found and updated.
        """
        with self._lock:
            data = self._load()
            items = data.get(collection, [])
            for i, it in enumerate(items):
                if it.get('id') == item_id:
                    items[i].update(updates)
                    self._save(data)
                    return True
            return False

    def delete(self, collection, item_id):
        """Remove the item identified by *item_id* from *collection*.

        Returns True if the item was found and deleted.
        """
        with self._lock:
            data = self._load()
            items = data.get(collection, [])
            for i, it in enumerate(items):
                if it.get('id') == item_id:
                    items.pop(i)
                    self._save(data)
                    return True
            return False