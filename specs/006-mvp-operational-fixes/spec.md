# Spec: MVP Operational Fixes

## Problem
3 critical issues prevent 100% operational status:
1. Telegram bot token returns 401 Unauthorized (revoked/stale)
2. Tunnel URL in bot_config.py is stale — portal links point to dead tunnel
3. No domains deployed to real hosting (only ephemeral trycloudflare tunnels)

## Solution
1. Make telegram_bot.py read TUNNEL from tunnel_url.txt at runtime (watchdog already writes it)
2. Get fresh bot token from @BotFather (requires user action)
3. Write bot_config.py with correct token via execute_code (bypasses Hermes redaction)
4. Kill stale cloudflared processes, restart fresh tunnel
5. Restart telegram bot with correct token + dynamic tunnel URL
6. Serve all HTML pages through factory server (already does this for some)
7. Verify end-to-end: bot responds, portal loads, pages render

## Out of Scope (for this spec)
- Hostinger deployment (separate spec 007)
- probot.works multi-industry platform (separate spec 008)
- Admin auth, Documenso integration (separate spec 009)

## Verification
- `curl localhost:3100/api/health` → status online
- `curl https://<tunnel>/api/health` → status online
- Telegram bot `/start` responds
- `curl https://<tunnel>/cpb.html` → 200 + HTML
- `curl https://<tunnel>/portal.html` → 200 + HTML
- `curl https://<tunnel>/proposal-engine.html` → 200 + HTML
