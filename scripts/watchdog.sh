#!/bin/bash
# watchdog.sh — Check if factory_server.py is running; restart if not
# Logs to /tmp/probot_watchdog.log
# Designed to run every 5 minutes via cron (registered by setup_cron.sh)

AGENTFORCE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
LOG_FILE="/tmp/probot_watchdog.log"
TIMESTAMP="$(date '+%Y-%m-%d %H:%M:%S')"

# Check if factory_server.py is running
if pgrep -f "python3.*factory_server.py" > /dev/null 2>&1; then
    echo "$TIMESTAMP [OK] factory_server.py is running" >> "$LOG_FILE"
else
    echo "$TIMESTAMP [DOWN] factory_server.py NOT found — restarting..." >> "$LOG_FILE"
    cd "$AGENTFORCE_DIR" || {
        echo "$TIMESTAMP [ERROR] Cannot cd to $AGENTFORCE_DIR" >> "$LOG_FILE"
        exit 1
    }
    nohup python3 factory_server.py >> /tmp/factory_server.log 2>&1 &
    PID=$!
    echo "$TIMESTAMP [RESTART] Started factory_server.py with PID $PID" >> "$LOG_FILE"
fi