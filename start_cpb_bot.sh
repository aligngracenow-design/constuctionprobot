#!/bin/bash
# Start ConstructionProBot
cd /opt/data/green-touch-pro
source venv/bin/activate
export TELEGRAM_BOT_TOKEN="8939***5g"
export TELEGRAM_BOT_KEY="8939***5g"
export TUNNEL_URL="https://explain-thumbnail-army-casey.trycloudflare.com"
export FACTORY_URL="http://localhost:3100"
python3 /opt/data/agentforce/telegram_bot.py
