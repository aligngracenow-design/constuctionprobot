---
title: "MURVIS AI OS"
created: 2026-07-20
updated: 2026-07-20
type: entity
tags:
  - murvis
  - api
  - backend
  - bot
  - live
  - hermes
  - openrouter
  - elevenlabs
  - telegram
---

# MURVIS — Multi-Universal Reasoning Virtual Intelligence System

MURVIS is an Iron Man-style AI operating system that serves as the permanent access point and command center for the entire Ryan Williams business ecosystem. It runs as a Python HTTP gateway server with a web-based Heads-Up Display ([[ironman-hud|Iron Man HUD]]), voice synthesis, Telegram bot integration, and AI chat capabilities.

## Architecture

MURVIS is a single-file Python 3 server (`murvis_server.py`) using `http.server` with a `ThreadingMixIn` for concurrent request handling:

```
┌──────────────────────────────────────┐
│         MURVIS Gateway :3100         │
├──────────┬──────────┬────────────────┤
│  /murvis │  /api/*  │  Telegram Bot  │
│  (HUD)   │  (REST)  │  (polling)     │
└──────────┴──────────┴────────────────┘
            │           │
    ┌───────┴───┐   ┌──┴──────────┐
    │ OpenAI    │   │ ElevenLabs   │
    │ GPT-3.5   │   │ Flash v2.5   │
    └───────────┘   └──────────────┘
```

- **Port**: 3100 (configurable via `MURVIS_PORT` env var)
- **Model**: GPT-3.5-turbo (via OpenAI API or OpenRouter)
- **Voice**: ElevenLabs Flash v2.5 (voice ID: `goT3UYdM9bhm0n2lmKQx`)
- **Server**: ThreadingHTTPServer with daemon threads

## API Endpoints

### Authentication
- `POST /api/login` — password-based login, returns 64-char hex token (24h expiry)
- `GET /api/verify/{token}` — session token validation with auto-refresh

### Core APIs
- `GET /api/health` — system status (model, voice, key validity, active sessions)
- `POST /api/chat` — AI chat with message history, returns GPT-3.5-turbo responses
- `POST /api/voice` — text-to-speech via ElevenLabs, returns audio/mpeg
- `POST /api/telegram` — Telegram webhook receiver for bot messages

### Static
- `GET /` or `/murvis` or `/login` — serves the Iron Man HUD HTML (`murvis.html`)

## The Agent Swarm

MURVIS commands a 15-agent swarm (see [[agent-swarm]] for full details):

| Agent | Role | Status |
|-------|------|--------|
| 📡 Hermes | Communications | online |
| 🦉 Athena | Strategy | online |
| ⚒️ Forge | Development | working |
| 🔮 Oracle | Research | online |
| 🛰️ Scout | Monitoring | working |
| 🏗️ Builder | Construction | online |
| 🛡️ Guardian | Security | online |
| 👁️ Sentinel | Cybersecurity | idle |
| 🧭 Navigator | Scheduling | online |
| 📐 Architect | Design | idle |
| 🔥 Phoenix | Recovery | idle |
| 💼 Sales Agent | Sales | working |
| 📊 Finance | Finance | online |
| ⚖️ Legal | Legal | idle |
| 🏛️ GovCon | Government | working |

## Telegram Gateway

MURVIS exposes a [[telegram-gateway|Telegram integration]] via the `@GreenTouchMVPbot` bot. Supported slash commands:

- `/start` — welcome message with agent count and system status
- `/status` — system health check
- `/agents` — list first 8 agents with status
- `/mission` — active mission progress
- `/murvis` — web HUD link
- `/help` — command list

Messages without a slash command are routed to the AI brain (GPT-3.5-turbo).

## Session Management

- Tokens: 64-character hex, generated via `secrets.token_hex(32)`
- Expiry: 24 hours, auto-refreshed on each validation
- Stored in-memory Python dict (not persistent across restarts)
- Password: configurable (current: `WeBuildDifferent`)

## CORS

All API endpoints return `Access-Control-Allow-Origin: *` for cross-origin access.

## See Also

- [[agent-swarm]] — the 15-agent architecture MURVIS commands
- [[ironman-hud]] — the web-based mission control interface
- [[telegram-gateway]] — Telegram bot integration pattern
- [[agentforce]] — the AI employee platform MURVIS supports
- [[greentouch]] — GreenTouch Builders powered by MURVIS