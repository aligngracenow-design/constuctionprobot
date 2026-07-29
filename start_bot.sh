#!/bin/bash
# Start Green Touch Platform Telegram Bot
source /opt/data/.env
source /opt/data/green-touch-pro/venv/bin/activate
export TELEGRAM_BOT_TOKEN="${TELEGRAM_BOT_KEY}"
export FACTORY_URL="http://localhost:3100"
cd /opt/data/green-touch-pro
echo "Starting Green Touch Platform Bot..."
python3 /opt/data/agentforce/telegram_bot.py
