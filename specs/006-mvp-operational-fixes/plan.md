# Plan: MVP Operational Fixes

## Phase 1: Tunnel Sync Fix (no user input needed)
1. Patch telegram_bot.py: read TUNNEL from tunnel_url.txt at runtime, fallback to bot_config.py
2. Update bot_config.py TUNNEL to match tunnel_url.txt
3. Kill dead cloudflared processes, keep the working one
4. Verify tunnel health

## Phase 2: Bot Token Fix (needs user — ask once, then proceed)
1. Ask user for new bot token from @BotFather
2. Write token to bot_config.py via execute_code
3. Restart telegram bot process
4. Verify /start responds

## Phase 3: Page Serving + Domain Fix
1. Check which HTML pages factory server already serves
2. Add any missing pages to factory server routes
3. Verify all pages load through tunnel
4. Set up greentouch.pro, constructionprobot.com, probot.works DNS/redirects

## Phase 4: End-to-End Verification
1. Browser test: tunnel URL loads all pages
2. Bot test: /start, /status, /projects respond
3. Portal test: generate token, load portal
4. Factory test: all API endpoints respond
