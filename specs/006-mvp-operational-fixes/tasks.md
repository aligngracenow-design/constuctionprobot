# Tasks: MVP Operational Fixes

- [ ] T1: Patch telegram_bot.py — read TUNNEL from tunnel_url.txt at runtime
- [ ] T2: Update bot_config.py TUNNEL to current working tunnel URL
- [ ] T3: Kill dead cloudflared processes, verify working tunnel
- [ ] T4: Ask user for new bot token from @BotFather
- [ ] T5: Write new token to bot_config.py via execute_code
- [ ] T6: Restart telegram bot with correct token + dynamic tunnel
- [ ] T7: Verify all HTML pages served by factory (cpb.html, portal.html, proposal-engine.html, pitch-deck.html)
- [ ] T8: Add missing page routes to factory server if needed
- [ ] T9: Verify greentouch.pro index.html, cpb.html, pitch-deck.html content
- [ ] T10: Set up domain deployment (Hostinger or DNS redirect)
- [ ] T11: Browser verify all live surfaces through tunnel
- [ ] T12: Bot end-to-end test (/start, /status, /projects, /portal)
- [ ] T13: Final status report
