"""Supabase-backed storage implementing the StorageInterface.

Drop-in replacement for JsonStorage — points the same abstract
interface at a Postgres-backed Supabase project.  Uses the anon
(publishable) key so that RLS policies control access.

Environment variables
---------------------
SUPABASE_URL : str
    Project URL (e.g. https://xxxxx.supabase.co).
SUPABASE_KEY : str
    Publishable (anon) key.  Falls back to the hard-coded default
    for the ProBot project.
"""

from __future__ import annotations

import os
import uuid
from typing import Any, Dict, List, Optional

from supabase import create_client, Client

from storage_interface import StorageInterface

# ── Configuration ──────────────────────────────────────────────
# Default to the ProBot project; override via env vars.
_SUPABASE_URL = os.environ.get(
    "SUPABASE_URL",
    "https://suwwwwqqkiiyrafwnpba.supabase.co",
)
_SUPABASE_KEY = os.environ.get(
    "SUPABASE_KEY",
    "sb_publishable_nZ_3WNJrUVVhEaJhnK3A_Q_Kq4kLExh",
)


class SupabaseStorage(StorageInterface):
    """StorageInterface backed by Supabase (Postgres).

    Parameters
    ----------
    url : str, optional
        Supabase project URL.
    key : str, optional
        Publishable (anon) API key.
    """

    def __init__(
        self,
        url: Optional[str] = None,
        key: Optional[str] = None,
    ) -> None:
        self._url: str = url or _SUPABASE_URL
        self._key: str = key or _SUPABASE_KEY
        self._client: Client = create_client(self._url, self._key)

    # ── StorageInterface required methods ────────────────────────

    def get(self, collection: str, **filters: Any) -> list[dict]:
        """Return items from *collection*, optionally filtered.

        Each keyword in *filters* is treated as ``field == value``.
        """
        query = self._client.table(collection).select("*")
        for field, value in filters.items():
            query = query.eq(field, value)
        result = query.execute()
        return result.data or []

    def put(self, collection: str, item: dict) -> str:
        """Insert *item* into *collection* and return its id.

        A UUID is auto-generated if the item doesn't have an ``id``
        field, and ``created_at`` is stamped unless already present.
        """
        payload = dict(item)

        # Generate a UUID id if missing
        if not payload.get("id"):
            payload["id"] = str(uuid.uuid4())

        # Stamp created_at if not provided
        if "created_at" not in payload:
            from datetime import datetime, timezone
            payload["created_at"] = datetime.now(timezone.utc).isoformat()

        result = self._client.table(collection).insert(payload).execute()
        inserted = result.data
        if inserted and isinstance(inserted, list) and len(inserted) > 0:
            return str(inserted[0].get("id", payload.get("id", "")))
        return str(payload.get("id", ""))

    def update(
        self, collection: str, item_id: str, updates: dict
    ) -> bool:
        """Update the item identified by *item_id* in *collection*.

        Returns True if at least one row was updated.
        """
        result = (
            self._client.table(collection)
            .update(updates)
            .eq("id", item_id)
            .execute()
        )
        data = result.data
        return bool(data and len(data) > 0)

    def delete(self, collection: str, item_id: str) -> bool:
        """Remove the item identified by *item_id* from *collection*.

        Returns True if the item was deleted.
        """
        result = (
            self._client.table(collection)
            .delete()
            .eq("id", item_id)
            .execute()
        )
        data = result.data
        return bool(data and len(data) > 0)

    # ── Extended helpers ─────────────────────────────────────────

    def query(self, collection: str, **filters: Any) -> list[dict]:
        """Alias for ``get`` — matches the api_gateway call pattern."""
        return self.get(collection, **filters)

    def list_all(self, collection: str) -> list[dict]:
        """Return every row in *collection* (no filters)."""
        return self.get(collection)