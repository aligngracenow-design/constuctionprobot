# Spec: ProBot Contracting Flow & How-To Guides
## Problem
Users don't know how ProBot pieces fit together. Two bots, 7 pages, 30+ commands — no map.

## What to build

### 1. ProBot Flow Page (new frontend page)
- Visual flow: Lead → Qualify → Bid → Propose → Send → Award → Build → Close
- Each step shows: which bot, which command, what happens
- Simple icons, one sentence per step
- "Start Your First Project" button that opens Blueprint Wizard

### 2. Bot Command Cards (on hero page or bot help)
- @ProbotAiBot: quick reference card (10 most-used commands)
- @WorkerProbot: quick reference card (10 most-used commands)
- Show in bot /help responses too

### 3. Streamlined Contracting
- Add /flow command to @ProbotAiBot — returns the step-by-step flow as a message
- Add "Quick Contract" button to Proposal Engine — generates proposal, teams, and sends in 3 clicks

## Non-goals
- Don't rebuild the existing pages
- Don't change the bot command implementations
- Don't touch the server API

## Files
- frontend/src/pages/ProBotFlow.tsx — new how-to flow page
- frontend/src/App.tsx — add route + hero button
- telegram_bot.py — add /flow command