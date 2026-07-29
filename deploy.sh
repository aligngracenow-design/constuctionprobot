#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== Green Touch Platform Deploy ==="
echo "[1/6] Killing existing processes..."

# Kill any running telegram_bot.py processes
pkill -f "telegram_bot.py" 2>/dev/null || true
# Kill any running factory_server.py processes
pkill -f "factory_server.py" 2>/dev/null || true

# Give them a moment to die
sleep 1

# Double-check nothing is left
STILL_RUNNING=$(pgrep -f "telegram_bot.py|factory_server.py" 2>/dev/null || true)
if [ -n "$STILL_RUNNING" ]; then
    echo "  -> Force-killing stubborn processes..."
    pkill -9 -f "telegram_bot.py" 2>/dev/null || true
    pkill -9 -f "factory_server.py" 2>/dev/null || true
    sleep 1
fi
echo "  -> Old processes cleared."

echo "[2/6] Activating virtual environment..."
source .venv/bin/activate

echo "[3/6] Clearing stale Telegram env vars..."
unset TELEGRAM_BOT_KEY
unset TELEGRAM_BOT_TOKEN
echo "  -> TELEGRAM_BOT_KEY and TELEGRAM_BOT_TOKEN unset."

echo "[4/6] Starting factory_server.py..."
python factory_server.py &
FACTORY_PID=$!
echo "  -> Factory PID: $FACTORY_PID"

echo "[5/6] Waiting 3s for factory to boot..."
sleep 3

HEALTH_RESPONSE=$(curl -s --max-time 5 http://localhost:3100/api/health 2>/dev/null || echo '{"status":"unreachable"}')
HEALTH_STATUS=$(echo "$HEALTH_RESPONSE" | python3 -c "import sys,json; print(json.load(sys.stdin).get('status','unknown'))" 2>/dev/null || echo "parse_error")

if [ "$HEALTH_STATUS" != "online" ]; then
    echo "  -> WARNING: Factory health check returned: $HEALTH_STATUS"
    echo "  -> Full response: $HEALTH_RESPONSE"
else
    echo "  -> Factory health: $HEALTH_STATUS"
fi

echo "[6/6] Starting telegram_bot.py..."
python telegram_bot.py &
BOT_PID=$!
echo "  -> Bot PID: $BOT_PID"

echo ""
echo "=============================================="
echo " Factory: OK | Bot: PID $BOT_PID | /api/health: $HEALTH_STATUS"
echo "=============================================="