#!/usr/bin/env python3
"""Migrate existing JSON data files into Supabase tables.

Reads the following JSON files and inserts their data into the
matching Supabase tables:

    factory_agents.json → team     (AI agents as team members)
    ops.json             → events  (issues, RFIs, punch items),
                           blueprints
    proposal-data.json   → projects, proposals, blueprints,
                           team (human staff), templates

Usage
-----
    python3 migrate_to_supabase.py          # dry-run (print what would be inserted)
    python3 migrate_to_supabase.py --commit  # actually insert into Supabase
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, List, Optional

from supabase_storage import SupabaseStorage

# ── Paths relative to this script ──────────────────────────────
HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"

FACTORY_AGENTS_PATH = DATA_DIR / "factory_agents.json"
OPS_PATH = DATA_DIR / "ops.json"
PROPOSAL_DATA_PATH = DATA_DIR / "proposal-data.json"


# ═══════════════════════════════════════════════════════════════
# Helper
# ═══════════════════════════════════════════════════════════════

def _ts() -> str:
    return datetime.now(timezone.utc).isoformat()


# ═══════════════════════════════════════════════════════════════
# Migration functions — each returns a list of (collection, item)
# ═══════════════════════════════════════════════════════════════

def migrate_factory_agents(path: Path) -> list[tuple[str, dict]]:
    """Map AI agents from factory_agents.json → team table."""
    if not path.exists():
        print(f"⚠  Skipping {path} — file not found", file=sys.stderr)
        return []

    data = json.loads(path.read_text())
    agents: list[dict] = data.get("agents", [])

    rows: list[tuple[str, dict]] = []
    for agent in agents:
        item = {
            "name": agent.get("name", ""),
            "role": agent.get("type", ""),
            "yrs": 0,
            "edu": "",
            "bio": agent.get("system_prompt", ""),
            "certs": agent.get("skills", []),
            "spec": [],
            "cap": agent.get("current_task", ""),
            "created_at": _ts(),
        }
        rows.append(("team", item))
    return rows


def migrate_ops(path: Path) -> list[tuple[str, dict]]:
    """Map issues/punch/rfis → events, blueprints → blueprints."""
    if not path.exists():
        print(f"⚠  Skipping {path} — file not found", file=sys.stderr)
        return []

    data = json.loads(path.read_text())
    rows: list[tuple[str, dict]] = []

    # Issues → events
    for issue in data.get("issues", []):
        item = {
            "project": issue.get("project", ""),
            "type": issue.get("type", ""),
            "source": "manual",
            "priority": "medium",
            "owner": issue.get("responsible") or issue.get("reported_by", ""),
            "status": issue.get("status", "open"),
            "title": (issue.get("description") or "")[:200],
            "description": issue.get("description", ""),
            "location": issue.get("location", ""),
            "metadata": {
                "photo_url": issue.get("photo_url", ""),
                "timestamp": issue.get("timestamp", ""),
                "reported_by": issue.get("reported_by", ""),
            },
            "created_at": issue.get("created_at", _ts()),
            "created_by": issue.get("reported_by", ""),
        }
        rows.append(("events", item))

    # RFIs → events
    for rfi in data.get("rfis", []):
        item = {
            "project": rfi.get("project", ""),
            "type": "rfi",
            "source": "manual",
            "priority": "medium",
            "status": rfi.get("status", "open"),
            "title": rfi.get("title", ""),
            "metadata": {},
            "created_at": rfi.get("created_at", _ts()),
        }
        rows.append(("events", item))

    # Punch items → events
    for punch in data.get("punch", []):
        item = {
            "project": punch.get("project", ""),
            "type": "punch",
            "source": "manual",
            "priority": punch.get("severity", "medium"),
            "status": "open",
            "title": punch.get("item", ""),
            "metadata": {},
            "created_at": punch.get("created_at", _ts()),
        }
        rows.append(("events", item))

    # Blueprints
    for bp in data.get("blueprints", []):
        item = {
            "company_name": bp.get("company_name", bp.get("company_data", {}).get("company_name", "")),
            "industry": bp.get("industry", ""),
            "company_data": bp.get("company_data"),
            "roi_data": bp.get("roi_data"),
            "scores": bp.get("scores"),
            "total_savings": bp.get("total_savings"),
            "overall_score": bp.get("overall_score"),
            "stage": bp.get("stage", bp.get("saved_at", "")),
            "created_at": bp.get("saved_at", _ts()),
        }
        rows.append(("blueprints", item))

    return rows


def migrate_proposal_data(path: Path) -> list[tuple[str, dict]]:
    """Map proposal-data.json → projects, proposals, blueprints, team, templates."""
    if not path.exists():
        print(f"⚠  Skipping {path} — file not found", file=sys.stderr)
        return []

    data = json.loads(path.read_text())
    rows: list[tuple[str, dict]] = []

    # Projects
    for proj in data.get("projects", []):
        item = {
            "name": proj.get("name", ""),
            "client": proj.get("client", ""),
            "type": proj.get("type", ""),
            "budget": float(proj.get("budget", 0)),
            "sqft": int(proj.get("sqft", 0)),
            "status": proj.get("status", ""),
            "completion_pct": int(proj.get("pct", 0)),
            "qualification": int(proj.get("score", 0)),
            "due_date": proj.get("due", ""),
            "created_at": _ts(),
        }
        rows.append(("projects", item))

    # Proposals
    for prop in data.get("proposals", []):
        item = {
            "title": prop.get("project", prop.get("no", "")),
            "data": {
                "no": prop.get("no", ""),
                "amount": prop.get("amount"),
                "preset": prop.get("preset", ""),
                "status": prop.get("status", ""),
                "experience": prop.get("exp", []),
            },
            "created_at": _ts(),
        }
        rows.append(("proposals", item))

    # Team (human staff)
    for member in data.get("team", []):
        item = {
            "name": member.get("name", ""),
            "role": member.get("role", ""),
            "yrs": int(member.get("yrs", 0)),
            "edu": member.get("edu", ""),
            "bio": member.get("bio", ""),
            "certs": member.get("certs", []),
            "spec": member.get("spec", []),
            "cap": member.get("cap", ""),
            "created_at": _ts(),
        }
        rows.append(("team", item))

    # Blueprints (from company + ROI data)
    company = data.get("company", {})
    if company:
        bp_item = {
            "company_name": company.get("name", ""),
            "industry": "GC",
            "company_data": company,
            "roi_data": None,
            "scores": None,
            "total_savings": None,
            "overall_score": None,
            "stage": "proposal",
            "created_at": _ts(),
        }
        rows.append(("blueprints", bp_item))

    # Templates
    for tmpl in data.get("templates", []):
        item = {
            "page_num": int(tmpl.get("n", 0)),
            "name": tmpl.get("page", ""),
            "category": tmpl.get("cat", ""),
            "required": bool(tmpl.get("req", True)),
            "created_at": _ts(),
        }
        rows.append(("templates", item))

    return rows


# ═══════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Migrate local JSON data into Supabase"
    )
    parser.add_argument(
        "--commit",
        action="store_true",
        help="Actually insert data (default: dry-run)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON (dry-run only)",
    )
    args = parser.parse_args()

    storage = SupabaseStorage()

    all_rows: list[tuple[str, dict]] = []
    all_rows.extend(migrate_factory_agents(FACTORY_AGENTS_PATH))
    all_rows.extend(migrate_ops(OPS_PATH))
    all_rows.extend(migrate_proposal_data(PROPOSAL_DATA_PATH))

    if not all_rows:
        print("No data found to migrate.", file=sys.stderr)
        return

    print(f"Found {len(all_rows)} records across tables:", file=sys.stderr)
    collections: dict[str, int] = {}
    for coll, _ in all_rows:
        collections[coll] = collections.get(coll, 0) + 1
    for coll, count in sorted(collections.items()):
        print(f"  {coll}: {count}", file=sys.stderr)

    if args.commit:
        inserted = 0
        errors = 0
        for collection, item in all_rows:
            try:
                rid = storage.put(collection, item)
                inserted += 1
                print(f"  ✓ {collection} → {rid}", file=sys.stderr)
            except Exception as exc:
                errors += 1
                print(f"  ✗ {collection} error: {exc}", file=sys.stderr)
        print(
            f"\nDone: {inserted} inserted, {errors} errors",
            file=sys.stderr,
        )
    elif args.json:
        print(json.dumps(
            [{"collection": c, "item": i} for c, i in all_rows],
            indent=2,
            default=str,
        ))
    else:
        # Default dry-run: print a summary per collection
        for collection, item in all_rows:
            title = item.get("name") or item.get("title") or item.get("company_name") or item.get("description", "")[:60]
            print(f"  [{collection}] {title}")


if __name__ == "__main__":
    main()