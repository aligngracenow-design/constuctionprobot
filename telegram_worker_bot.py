#!/usr/bin/env python3
"""
telegram_worker_bot.py — Launcher for @WorkerProbot

Field-ops bot: punch lists, RFIs, clock-in/out, toolbox talks,
daily reports, incident reports, photo intelligence /assign.

Uses the same core framework (telegram_bot.py) with WORKER_TOKEN
and a filtered field-command set.
"""
import os
import sys

# ── Select bot type BEFORE importing telegram_bot ──
os.environ['PROBOT_BOT_TYPE'] = 'worker'

# Ensure the project directory is on sys.path
_project_dir = os.path.dirname(os.path.abspath(__file__))
if _project_dir not in sys.path:
    sys.path.insert(0, _project_dir)

# Import and run the shared framework
import telegram_bot  # noqa: F401 — loads config, handlers, then calls main()

if __name__ == '__main__':
    # When run directly (python telegram_worker_bot.py), call main()
    telegram_bot.main()