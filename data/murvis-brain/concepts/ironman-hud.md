---
title: "Iron Man HUD Design Pattern"
created: 2026-07-20
updated: 2026-07-20
type: concept
tags:
  - murvis
  - frontend
  - dashboard
  - live
  - ironman
---

# The Iron Man HUD Design Pattern

The Iron Man HUD (Heads-Up Display) is the web-based mission control interface for the [[murvis|MURVIS AI OS]]. It is the visual manifestation of the system — a single-page dashboard styled after Tony Stark's JARVIS interface, providing real-time visibility into the entire [[agent-swarm|agent swarm]], active missions, and system health.

## Design Philosophy

Modeled after the holographic interfaces from the Iron Man films, the HUD follows these principles:

- **Dark theme** with green accent (#22c55e) — the signature Iron Man palette
- **Real-time status indicators** — live agent heartbeat, mission progress
- **Minimalist, high-density information** — maximum data with minimal chrome
- **Single-file delivery** — served as `murvis.html` from the MURVIS gateway server

## Technical Architecture

```
Browser (HUD) ←→ MURVIS Gateway (:3100)
     │                    │
     │  /api/health       │  Agent status
     │  /api/chat         │  AI interaction
     │  /api/voice        │  Voice synthesis
     │  /api/login        │  Session auth
     ▼                    ▼
  Iron Man UI         Agent Swarm
```

The HUD is served directly by the MURVIS gateway's `serve_html()` method. Authentication is handled via password login returning session tokens, which are verified on subsequent requests via `/api/verify/{token}`.

## Key Interface Elements

The HUD renders:

1. **Agent Swarm Grid** — 15 agents with emoji, name, role, and live status indicator
2. **Mission Dashboard** — active missions with completion percentages
3. **System Health** — model status, voice engine, API key validity, active sessions
4. **Chat Interface** — direct AI communication via `/api/chat`
5. **Voice Controls** — text-to-speech via ElevenLabs

## Styling

The HUD uses CSS custom properties for theming:

```css
--bg: #03050a;       /* near-black background */
--green: #22c55e;    /* primary accent — JARVIS green */
--surface: rgba(10,14,23,0.85);  /* card backgrounds */
--border: rgba(255,255,255,0.06); /* subtle borders */
```

Typography uses Inter (body) and JetBrains Mono (monospace/numbers) — a common pairing for technical dashboards.

## Access

- **URL**: `http://localhost:3100/murvis` (or configured host)
- **Password**: `WeBuildDifferent`
- **Session**: 24-hour token-based sessions

## Relationship to Other Systems

The HUD pattern extends to other products in the ecosystem:
- [[agentforce|AgentForce.works]] uses a green-on-dark theme with the same accent color
- The [[telegram-gateway|Telegram bot]] provides a text-based HUD alternative via `/status` and `/agents` commands

## See Also

- [[murvis]] — the gateway server that serves the HUD
- [[agent-swarm]] — the 15 agents rendered in the HUD
- [[telegram-gateway]] — the text-based command interface