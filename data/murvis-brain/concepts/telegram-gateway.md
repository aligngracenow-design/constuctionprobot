---
title: "Telegram Gateway Pattern"
created: 2026-07-20
updated: 2026-07-20
type: concept
tags:
  - telegram
  - bot
  - murvis
  - api
  - live
---

# Telegram Bot Integration Pattern

The Telegram Gateway is the text-based command interface for the [[murvis|MURVIS AI OS]], providing external access to the [[agent-swarm|agent swarm]] and system controls through a Telegram bot. It serves as a lightweight alternative to the [[ironman-hud|Iron Man HUD]] — accessible from any phone or device with Telegram.

## Architecture

MURVIS implements two parallel integration strategies:

### 1. Webhook Mode (Primary)
```
Telegram Server → POST /api/telegram → MURVIS Gateway → process → sendMessage
```
- Receives updates via the `/api/telegram` endpoint
- Processes messages synchronously and sends replies via Telegram API
- Requires a public webhook URL (`MURVIS_WEBHOOK_URL`)

### 2. Polling Mode (Fallback)
```
Background Thread → getUpdates loop → MURVIS Gateway → process → sendMessage
```
- A daemon thread polls `getUpdates` with `timeout=30`
- Tracks `offset` to avoid duplicate processing
- Auto-starts if `TELEGRAM_TOKEN` is configured

## Bot Identity

- **Bot**: `@GreenTouchMVPbot`
- **Token**: configured in `TELEGRAM_TOKEN` variable
- **Message format**: Markdown parse mode
- **Error handling**: Silent — send failures are caught and suppressed

## Slash Commands

| Command | Function | Example Output |
|---------|----------|---------------|
| `/start` | Welcome + system overview | Agent count, capabilities, command list |
| `/status` | System health check | Core: Online, 15 agents, model status |
| `/agents` | Swarm roster (first 8) | Emoji + Name + Status + Role per agent |
| `/mission` | Active mission progress | AgentForce 95%, GreenTouch 45%, GovCon 80% |
| `/murvis` | HUD web link | URL + password |
| `/help` | Full command reference | All available commands |

## Natural Language Fallback

Messages without a slash command prefix are routed to the AI brain:
```python
def process_telegram_msg(self, text):
    if text.startswith('/'):
        # handle command
    else:
        return self.get_ai_reply(text)  # → OpenAI GPT-3.5-turbo
```

The AI is configured with a MURVIS persona: "Iron Man-style AI operating system. Keep responses under 200 chars. Be direct, confident, useful."

## Implementation Details

```python
# Message sending
url = f'https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage?chat_id={chat_id}&text={encoded}&parse_mode=Markdown'
urllib.request.urlopen(url, timeout=10)

# Polling loop (background thread)
while True:
    url = f'https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates?offset={offset}&timeout=30'
    # process updates, increment offset, handle errors with 5s sleep
```

## Design Patterns

- **Dual-mode failover**: webhook preferred, polling as automatic fallback
- **Silent error suppression**: bot failures don't crash the server
- **Markdown formatting**: rich text in bot responses (bold, lists)
- **Stateless processing**: each message is processed independently with no conversation context

## See Also

- [[murvis]] — the gateway server implementing this pattern
- [[agent-swarm]] — the 15 agents accessible via `/agents` command
- [[ironman-hud]] — the web-based alternative interface
- [[agentforce]] — the AI employee platform accessed through this gateway