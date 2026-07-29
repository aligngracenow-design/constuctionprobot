#!/usr/bin/env bash

echo "=============================================="
echo " Green Touch Platform - Status"
echo "=============================================="

echo ""
echo "--- Running Python Processes ---"
ps aux | grep python | grep -v grep || echo "  (no Python processes running)"

echo ""
echo "--- Factory Health (/api/health) ---"
HEALTH=$(curl -s --max-time 5 http://localhost:3100/api/health 2>/dev/null || echo '{"status":"unreachable"}')
echo "  $HEALTH"

echo ""
echo "--- Bot Token Check (getMe) ---"
TOKEN="${TELEGRAM_BOT_TOKEN:-${TELEGRAM_BOT_KEY:-}}"
if [ -n "$TOKEN" ]; then
    curl -s --max-time 5 "https://api.telegram.org/bot${TOKEN}/getMe" 2>/dev/null || echo "  (curl failed)"
else
    echo "  (no token set — TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_KEY required)"
fi

echo ""
echo "--- Listening Ports ---"
ss -tlnp 2>/dev/null | grep -E '3100|443|80' || echo "  (no matching listeners)"

echo ""
echo "=============================================="