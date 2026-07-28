# Domain Deployment Guide

## Current State (2026-07-25)

All pages are live through the Cloudflare tunnel:
- **Working tunnel:** `https://shark-ceo-ship-civilization.trycloudflare.com`
- **Factory server:** `http://localhost:3100` (health: online)
- **All pages served:** index.html, cpb.html, portal.html, proposal-engine.html, pitch-deck.html, cpb-deck.html, audit.html

## Pages Available Through Tunnel

| Page | URL Path | Purpose |
|------|----------|---------|
| greentouch.pro main | `/index.html` | Marketing hub (Green Touch brand) |
| ConstructionProBot landing | `/cpb.html` | Product landing page (ConstructionProBot) |
| Proposal Engine | `/proposal-engine.html` | 32-page proposal builder |
| Client Portal | `/portal.html?token=XXX` | Token-based client/staff portal |
| Pitch Deck | `/pitch-deck.html` | 11-slide investor deck |
| CPB Visual Deck | `/cpb-deck.html` | ConstructionProBot visual pitch |
| AI Audit | `/audit.html` | AgentForce AI readiness audit |
| Mission Control | `/` | MURVIS command center HUD |

## Domain Setup (requires DNS access)

### greentouch.pro
1. Go to Hostinger hPanel → DNS Zone
2. Add A record: `@ → <VPS_IP>` (or use Hostinger's URL redirect to tunnel)
3. Alternative: Set up Cloudflare proxy → tunnel

### constructionprobot.com
1. Go to GoDaddy DNS (domain registered there)
2. Add A record or URL redirect to the tunnel URL
3. Or point to Hostinger VPS once deployed

### probot.works / probot.work
1. Set URL redirect at registrar to `https://<tunnel>/cpb.html`
2. Or use Cloudflare page rules for path routing

### What needs to happen for permanent deployment:
1. Deploy factory_server.py to Hostinger VPS (Docker)
2. Point all domain DNS to Hostinger VPS IP
3. Set up nginx reverse proxy: greentouch.pro → :3100, constructionprobot.com → :3100/cpb.html
4. SSL via Let's Encrypt
5. Cloudflare tunnel becomes backup only

## Temporary Solution (works now)
Share the tunnel URL directly:
- Main site: `https://<tunnel>/index.html`
- CPB landing: `https://<tunnel>/cpb.html`
- Portal: `https://<tunnel>/portal.html?token=<token>`
