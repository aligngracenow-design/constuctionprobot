#!/usr/bin/env bash
# cloudflared tunnel watchdog — auto-restarts on crash
set -euo pipefail

# Bump open file limit
ulimit -n 4096

TUNNEL="/opt/data/agentforce/cloudflared"
LOG="/opt/data/agentforce/cloudflared_watchdog.log"
TUNNEL_OUT="/opt/data/agentforce/cloudflared_tunnel_output.log"
PIDFILE="/opt/data/agentforce/cloudflared_watchdog.pid"
LOCKFILE="/opt/data/agentforce/cloudflared_watchdog.lock"

# Prevent duplicate watchdog instances
exec 9>"$LOCKFILE"
if ! flock -n 9; then
    echo "[$(date)] Watchdog already running (lock held). Exiting." | tee -a "$LOG"
    exit 1
fi

echo $$ > "$PIDFILE"

cleanup() {
    echo "[$(date)] Watchdog shutting down (signal received)" >> "$LOG"
    rm -f "$PIDFILE"
    exit 0
}
trap cleanup SIGTERM SIGINT SIGHUP

echo "[$(date)] Watchdog starting (pid=$$, ulimit -n=$(ulimit -n))" >> "$LOG"

# Track consecutive failures for backoff
FAILURES=0
MAX_BACKOFF=60

while true; do
    echo "[$(date)] Starting tunnel (attempt after ${FAILURES} failures)..." >> "$LOG"
    "$TUNNEL" tunnel --no-autoupdate run probot >> "$TUNNEL_OUT" 2>&1
    RC=$?

    if [[ "$RC" -eq 0 ]]; then
        # Clean exit — tunnel shut down gracefully (not a crash)
        # This can happen if another tunnel instance steals the connection
        echo "[$(date)] Tunnel exited cleanly (rc=$RC). Restarting in 3s..." >> "$LOG"
        FAILURES=0
        sleep 3
    else
        # Actual crash or error exit
        FAILURES=$((FAILURES + 1))
        BACKOFF=$((3 * FAILURES))
        if [[ "$BACKOFF" -gt "$MAX_BACKOFF" ]]; then
            BACKOFF=$MAX_BACKOFF
        fi
        echo "[$(date)] Tunnel exited with error (rc=$RC, failures=$FAILURES). Restarting in ${BACKOFF}s..." >> "$LOG"
        # Log last 5 lines of tunnel output for diagnostics
        tail -5 "$TUNNEL_OUT" >> "$LOG"
        sleep "$BACKOFF"
    fi
done