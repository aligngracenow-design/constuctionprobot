# Implementation Plan: Client Portal MVP

**Branch**: `003-client-portal` | **Date**: 2026-07-24 | **Spec**: [spec.md](./spec.md)

## Summary

Build a client-facing portal (`portal.html`) that gives project clients secure, token-based access to their project dashboard, team, messages, photos, documents, and decisions. Extends the existing factory_server.py with portal API endpoints and reuses workspace data structures from Phase 2.

## Technical Context

**Language/Version**: Python 3.13 (server), Vanilla JS ES6+ (client)

**Primary Dependencies**: None new — reuses existing factory_server.py (http.server, json, secrets)

**Storage**: File-based JSON under `data/projects/{workspace-id}/portal/`

**Testing**: Manual — `curl` API checks + `browser_console` for client-side validation

**Target Platform**: Linux server (factory_server.py:3100), Cloudflare tunnel for external access

**Project Type**: Web app (single-file HTML + external JS, served statically)

**Performance Goals**: <200ms API response, <1s portal page load

**Constraints**: No new dependencies, no build tools, no npm. Must work through Cloudflare tunnel (external JS files with cache-busting query params).

**Scale/Scope**: 1 portal.html file, 1 portal.js file, ~8 new API endpoints, ~200 lines of server code

## Constitution Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Single-File Deployable | ✅ | `portal.html` is a standalone shell loading `portal.js` externally — same pattern as proposal engine |
| II. Editable In-Place | ✅ | Admin edits client info and decisions from workspace view; client sends messages in portal |
| III. Brand Consistency | ✅ | Portal reuses Green Touch CSS variables, fonts, logo from proposal engine |
| IV. Proposal as Product | ✅ | Portal extends the proposal → project → client lifecycle |
| V. Keep What Works | ✅ | Reuses factory_server.py, workspace API, upload endpoint, team data — no new services |

## Architecture

```
┌─────────────────────────────────────────────────┐
│                 factory_server.py                 │
│                                                   │
│  ┌────────────┐  ┌────────────┐  ┌─────────────┐ │
│  │ Proposal   │  │ Workspace  │  │  Portal     │ │
│  │ Engine     │  │ (Phase 2)  │  │  (Phase 3)  │ │
│  │            │  │            │  │             │ │
│  │ proposal-  │  │ /api/      │  │ /api/portal/ │ │
│  │ engine.html│  │ workspace/ │  │ {token}/*   │ │
│  └────────────┘  └────────────┘  └─────────────┘ │
│                                                   │
│  ┌──────────────────────────────────────────┐    │
│  │         Static File Serving               │    │
│  │  portal.html + portal.js (new)            │    │
│  └──────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘
```

### Client Flow

```
1. Admin opens workspace detail → clicks "Invite Client"
2. Admin enters client name + email → POST /api/workspace/{id}/invite-client
3. Server generates token (secrets.token_urlsafe(32))
4. Server saves portal/client.json with token + client info
5. Admin shares portal URL: /portal.html?token=xxx
6. Client opens URL → portal.js reads ?token=xxx
7. portal.js calls /api/portal/{token}/auth → validates token
8. If valid → loads dashboard, team, messages, etc.
9. If invalid → shows "Access Denied"
```

### Message Routing Logic

```
Category → Role mapping (evaluated against workspace team.json):
  General      → Project Manager (fallback: first assigned Level 2)
  Schedule     → Superintendent (fallback: PM)
  Budget       → Project Manager (fallback: Accounting)
  Safety       → Safety Officer (fallback: PM)
  Quality      → Superintendent (fallback: PM)
  Change Order → Project Manager
```

## Structure

### New Files
- `portal.html` — Standalone HTML shell (CSS + logo, loads portal.js)
- `portal.js` — All portal logic (auth, dashboard, messages, decisions, photos)

### Modified Files
- `factory_server.py` — Add portal API endpoints + serve portal.html/portal.js
- `proposal-app.js` — Add "Invite Client" button on workspace detail view

### New API Endpoints
| Endpoint | Method | Handler |
|----------|--------|---------|
| `/api/workspace/{id}/invite-client` | POST | `handle_invite_client` |
| `/api/portal/{token}/auth` | GET | `handle_portal_auth` |
| `/api/portal/{token}/dashboard` | GET | `handle_portal_dashboard` |
| `/api/portal/{token}/messages` | GET | `handle_portal_messages_get` |
| `/api/portal/{token}/messages` | POST | `handle_portal_messages_post` |
| `/api/portal/{token}/decisions` | GET | `handle_portal_decisions_get` |
| `/api/portal/{token}/decisions/{id}/approve` | POST | `handle_portal_decision_approve` |
| `/api/portal/{token}/decisions/{id}/reject` | POST | `handle_portal_decision_reject` |

## Implementation Order

1. Server: portal storage helpers (read/write portal JSON files)
2. Server: invite-client endpoint (generates token, saves client.json)
3. Server: portal auth endpoint (validate token → workspace)
4. Server: dashboard endpoint (project + team + stats + activity)
5. Server: messages endpoints (GET list + POST send with routing)
6. Server: decisions endpoints (GET list + POST approve/reject)
7. Server: serve portal.html + portal.js statically
8. Client: portal.html shell (branding, CSS, mobile-responsive)
9. Client: portal.js — auth check + access denied
10. Client: portal.js — dashboard render (stats, team, activity)
11. Client: portal.js — message composer with category routing
12. Client: portal.js — decisions approve/reject
13. Client: portal.js — photos + documents (reuse /uploads)
14. Frontend: add "Invite Client" button to workspace detail in proposal-app.js
15. Test: full flow (invite → login → dashboard → message → decision)
