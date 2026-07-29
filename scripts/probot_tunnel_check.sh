#!/bin/bash
# ProBot Tunnel Check — runs every 30min
TUNNEL_URL=$(cat /opt/data/agentforce/tunnel_url.txt 2>/dev/null)
TUNNEL_PID=$(pgrep -f cloudflared 2>/dev/null)
if [ -n "$TUNNEL_PID" ] && [ -n "$TUNNEL_URL" ]; then
    echo "Tunnel OK — $TUNNEL_URL"
elif [ -n "$TUNNEL_PID" ]; then
    echo "Tunnel process running but no URL file found"
else
    echo "ALERT: Cloudflare tunnel is DOWN"
fi