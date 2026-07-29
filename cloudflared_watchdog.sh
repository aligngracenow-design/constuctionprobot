#!/usr/bin/env bash
# cloudflared tunnel watchdog — auto-restarts on crash
TUNNEL="/opt/data/agentforce/cloudflared"
LOG="/opt/data/agentforce/cloudflared_watchdog.log"
echo "[$(date)] Watchdog starting" >> "$LOG"
while true; do
  echo "[$(date)] Starting tunnel..." >> "$LOG"
  "$TUNNEL" tunnel run probot 2>&1
  RC=$?
  echo "[$(date)] Tunnel exited (rc=$RC). Restarting in 3s..." >> "$LOG"
  sleep 3
done