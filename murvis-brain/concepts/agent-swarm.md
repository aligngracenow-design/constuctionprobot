---
title: "Agent Swarm Architecture"
created: 2026-07-20
updated: 2026-07-20
type: concept
tags:
  - murvis
  - agent
  - architecture
  - live
  - hermes
---

# The 15-Agent MURVIS Swarm Architecture

The MURVIS AI OS commands a swarm of 15 specialized AI agents, each with a distinct role, emoji identifier, and operational status. This is the core coordination layer of the [[murvis|MURVIS AI OS]], inspired by Iron Man's JARVIS — a multi-agent system where specialized agents collaborate under a central command.

## Swarm Roster

```
📡 Hermes        — Communications     [online]
🦉 Athena        — Strategy           [online]
⚒️ Forge         — Development        [working]
🔮 Oracle        — Research           [online]
🛰️ Scout         — Monitoring         [working]
🏗️ Builder       — Construction       [online]
🛡️ Guardian      — Security           [online]
👁️ Sentinel      — Cybersecurity      [idle]
🧭 Navigator     — Scheduling         [online]
📐 Architect     — Design             [idle]
🔥 Phoenix       — Recovery           [idle]
💼 Sales Agent   — Sales              [working]
📊 Finance       — Finance            [online]
⚖️ Legal         — Legal              [idle]
🏛️ GovCon        — Government         [working]
```

## Status States

Each agent can be in one of three states:
- **online** — ready and available
- **working** — actively executing a task
- **idle** — deployed but not currently assigned

## Agent Categories

### Active Core (online/working)
The always-on backbone: Hermes (comms), Athena (strategy), Oracle (research), Builder (construction), Guardian (security), Navigator (scheduling), Finance, plus three working agents: Forge (development), Scout (monitoring), Sales Agent, and GovCon.

### Standby Pool (idle)
Agents that activate when needed: Sentinel (cybersecurity threats), Architect (design work), Phoenix (disaster recovery), Legal (contracts/compliance).

## How the Swarm Works

1. **Central Gateway**: [[murvis|MURVIS Gateway]] (:3100) receives requests and routes to the appropriate agent
2. **Agent Specialization**: Each agent has a single responsibility domain
3. **Status Awareness**: The swarm maintains real-time status visibility via the [[ironman-hud|Iron Man HUD]]
4. **Telegram Interface**: External commands route through the [[telegram-gateway|Telegram bot]] (`/agents` command lists the swarm)

## Swarm in Action

The swarm supports multiple concurrent missions:
- **AgentForce.works** — 95% complete (Sales Agent, Forge, Oracle)
- **GreenTouch Pro** — 45% complete (Builder, Architect, Navigator)
- **GovCon Pipeline** — 80% complete (GovCon, Oracle, Legal)
- **MURVIS AI OS** — Live (Hermes, Guardian, Phoenix)

## Design Principles

- **Specialization over generalization**: 15 narrow agents beat one general agent
- **Emoji-first identification**: each agent has a unique visual identifier for the HUD
- **Stateless agents, stateful swarm**: individual agents are stateless; coordination is managed by the MURVIS gateway
- **Human-in-the-loop**: high-stakes actions require approval (via [[agentforce|AgentForce]] platform)

## See Also

- [[murvis]] — the AI OS that hosts the swarm
- [[ironman-hud]] — the visual interface for swarm monitoring
- [[telegram-gateway]] — external command interface for the swarm
- [[govcon]] — GovCon pipeline powered by the GovCon agent