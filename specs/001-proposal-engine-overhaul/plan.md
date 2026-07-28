# Implementation Plan: Proposal Engine Overhaul

**Branch**: `001-proposal-engine-overhaul` | **Date**: 2026-07-21 | **Spec**: [spec.md](./spec.md)

## Summary

The proposal engine already has all 18 functional requirements implemented. The overhaul confirms every fix renders correctly, closes remaining gaps, and runs an end-to-end validation. No new architecture — ponytail: reuse what works.

## Technical Context

**Language/Version**: Python 3.13 (server), Vanilla JS ES6 (frontend)
**Primary Dependencies**: factory_server.py (http.server + threading), none for frontend
**Storage**: JSON file (`data/proposal-data.json`), filesystem for uploads
**Testing**: curl-based API verification, browser console validation
**Target Platform**: Linux server behind Cloudflare tunnel, any modern browser
**Project Type**: Single-file web application with Python backend
**Constraints**: Serve via factory_server.py on port 3100, tunnel URL may rotate

## Constitution Check

| Principle | Status |
|---|---|
| I. Single-File Deployable | ✅ proposal-engine.html + 3 JS files + 1 CSS inline |
| II. Editable In-Place | ✅ All tabs have edit/save |
| III. Brand Consistency | ✅ IMG_3096.jpg in header + cover |
| IV. Proposal as Product | ✅ 21 pages, team matching, experience auto-match |
| V. Keep What Works | ✅ Reuses factory_server.py APIs |

## Project Structure

```
agentforce/
├── proposal-engine.html      # Main entry point
├── proposal-data.js           # Static defaults (fallback)
├── proposal-render.js         # Document generator
├── proposal-app.js            # App logic + edit mode
├── factory_server.py          # Backend API (GET/POST /api/proposal-data, /api/upload)
├── data/
│   ├── proposal-data.json     # Persisted editable data
│   └── uploads/IMG_3096.jpg   # Brand letterhead
├── .specify/memory/constitution.md
└── specs/001-proposal-engine-overhaul/
    ├── spec.md
    ├── plan.md
    └── tasks.md
```

## Complexity Tracking

None. Existing architecture is minimal — ponytail confirms no new layers needed.
