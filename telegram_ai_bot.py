#!/usr/bin/env python3
"""
telegram_ai_bot.py — Launcher for @ProbotAiBot

Office/AI bot: dashboard, brain chat, proposals, exec commands,
read-only views, sub finder, reminders.

Uses the same core framework (telegram_bot.py) with AI_TOKEN
and a filtered office-command set.
"""
import os
import sys

# ── Select bot type BEFORE importing telegram_bot ──
os.environ['PROBOT_BOT_TYPE'] = 'ai'

# Ensure the project directory is on sys.path
_project_dir = os.path.dirname(os.path.abspath(__file__))
if _project_dir not in sys.path:
    sys.path.insert(0, _project_dir)

# Import and run the shared framework
import telegram_bot  # noqa: F401 — loads config, handlers, then calls main()

if __name__ == '__main__':
    # When run directly (python telegram_ai_bot.py), call main()
    telegram_bot.main()