# ProBot Blueprint Engine

## Goal
One unified platform: probot.works/blueprint — a 7-stage Digital Twin Assessment with ROI engine, agent matching, and executive summary.

## Architecture
- **blueprint.html** — Single SPA, vanilla JS, dark theme. 34 questions → ROI → scores → agents → exec summary → cost of doing nothing → CTA
- **factory_server.py** — POST/GET /api/blueprint endpoints (save/retrieve assessments)
- **factory_ai_mixin.py** — AI-powered executive summary + cost of doing nothing + agent recommendations

## Stages
0. Company profile (6 fields)
1. Company DNA (5 questions)
2. Process DNA (7 questions)
3. Human DNA (5 questions)
4. Knowledge DNA (4 questions)
5. Communication DNA (5 questions)
6. Financial DNA (7 questions)
7. ROI Engine (auto-calc, 7 savings categories)
8. Digital Twin Score (5 scores, 0-100)
9. AI Workforce (matched from 22 templates, backed by audit findings)
10. Cost of Doing Nothing (AI-generated, 5-part)
11. Executive Summary (AI-generated, structured)

## Agent Assignments
| Agent | File | Task |
|-------|------|------|
| 1 | blueprint.html (NEW) | Full SPA with all 7 stages + ROI engine + results rendering |
| 2 | factory_server.py (EDIT) | Add /api/blueprint POST/GET endpoints |
| 3 | factory_ai_mixin.py (EDIT) | Add AI exec summary + cost-of-nothing + agent recommend endpoints |
