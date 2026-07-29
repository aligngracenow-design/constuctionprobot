#!/usr/bin/env python3
"""Email → Event Pipeline for ProBot.

Polls contact@probot.work via himalaya CLI, parses unread emails
for construction keywords, and POSTs them as events to the
ProBot event bus.

Usage:
  python3 email_pipeline.py --once     # Single check
  python3 email_pipeline.py --watch    # Poll every 60s

No credentials stored in this file — uses himalaya's account config.
"""

import json
import re
import subprocess
import sys
import time
import urllib.request

EVENT_URL = "http://localhost:3100/api/events"
TASK_ROUTE_URL = "http://localhost:3100/api/integrations/meetings/analyze"  # will use route_email pattern
HIMALAYA = "/opt/data/.local/bin/himalaya"
ACCOUNT = "probot"

# ── Email → Task routing (calls accountability mixin) ──────────
def route_email_to_task(subject, body, project):
    """Route a classified email to the accountability engine as a task."""
    import urllib.request as _ur
    event_type, priority = classify_email(subject, body)
    data = json.dumps({
        'subject': subject[:200],
        'body': body[:1000],
        'project': project,
        'event_type': event_type,
        'priority': priority,
    }).encode()
    try:
        req = _ur.Request(
            "http://localhost:3100/api/integrations/meetings/analyze",
            data=data, headers={"Content-Type": "application/json"}
        )
        with _ur.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read())
            return result
    except Exception as e:
        print(f"  ⚠️  Task routing failed: {e}")
        return None

# ── Keyword → event type mapping ──────────────────────────────
KEYWORD_MAP = [
    (r"rfi|request.*information", "rfi"),
    (r"change order|co\b.*\$\d|\bchangeorder", "decision"),
    (r"approved|approval", "decision"),
    (r"urgent|emergency|asap", "risk"),
    (r"punch|punch.?list|punch.?item", "task"),
    (r"po\b|purchase order", "task"),
    (r"incident|safety|accident|injury", "risk"),
    (r"invoice|payment|billing", "task"),
    (r"schedule|deadline|delay", "risk"),
    (r"submittal|shop drawing", "task"),
]


def classify_email(subject, body):
    """Return (event_type, priority) based on email content."""
    text = f"{subject} {body}".lower()
    for pattern, event_type in KEYWORD_MAP:
        if re.search(pattern, text):
            prio = "high" if event_type == "risk" else "medium"
            return event_type, prio
    return "note", "low"


def extract_project(subject, body):
    """Try to extract project name from subject/body."""
    combined = f"{subject} {body[:200]}"
    # Match "Re: Project Name — ..." or "[ProjectName]"
    m = re.search(r"(?:Re:\s*)?([A-Z][A-Za-z\s&]+?)(?:\s*[—–-]|\s*\[)", combined)
    if m:
        return m.group(1).strip()
    return "Unknown Project"


def post_event(event):
    """POST event to the event bus."""
    data = json.dumps(event).encode()
    req = urllib.request.Request(
        EVENT_URL, data=data, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception as e:
        print(f"  ⚠️  Failed to POST event: {e}")
        return False


def mark_read(email_id):
    """Mark email as read via himalaya."""
    subprocess.run(
        [HIMALAYA, "flag", "add", "seen", "-a", ACCOUNT, "-s", str(email_id)],
        capture_output=True,
        timeout=15,
    )


def check_email():
    """Check unread emails, convert to events, mark read."""
    result = subprocess.run(
        [HIMALAYA, "envelope", "list", "-a", ACCOUNT, "-w", "120", "flag", "unseen"],
        capture_output=True,
        text=True,
        timeout=30,
    )

    if result.returncode != 0:
        print(f"himalaya error: {result.stderr[:200]}")
        return 0

    lines = result.stdout.strip().split("\n")
    if not lines or lines == [""]:
        return 0

    processed = 0
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # himalaya list output: "id │ subject │ from │ date"
        parts = [p.strip() for p in line.split("│")]
        if len(parts) < 2:
            continue

        email_id = parts[0] if len(parts) > 0 else ""
        subject = parts[1] if len(parts) > 1 else "(no subject)"

        # Get body
        body_result = subprocess.run(
            [HIMALAYA, "message", "read", "-a", ACCOUNT, "-t", "plain", str(email_id)],
            capture_output=True,
            text=True,
            timeout=15,
        )
        body = body_result.stdout[:1000]

        event_type, priority = classify_email(subject, body)
        project = extract_project(subject, body)

        event = {
            "project": project,
            "type": event_type,
            "source": "email",
            "priority": priority,
            "owner": "auto",
            "title": subject[:200],
            "description": body[:500],
            "metadata": json.dumps({"email_id": email_id, "account": ACCOUNT}),
        }

        if post_event(event):
            mark_read(email_id)
            processed += 1
            print(f"  ✅ [{event_type}] {subject[:60]}")

    return processed


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("--once", "--watch"):
        print(__doc__)
        sys.exit(1)

    mode = sys.argv[1]

    if mode == "--once":
        print("📧 Checking unread emails...")
        n = check_email()
        print(f"Done. {n} email(s) processed.")

    elif mode == "--watch":
        print("📧 Email pipeline watching (every 60s)...")
        while True:
            n = check_email()
            if n:
                print(f"  → {n} email(s) processed at {time.strftime('%H:%M:%S')}")
            time.sleep(60)


if __name__ == "__main__":
    main()