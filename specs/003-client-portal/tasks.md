# Tasks: Client Portal MVP

**Input**: Design documents from `/specs/003-client-portal/`

**Prerequisites**: plan.md (required), spec.md (required for user stories)

**Organization**: Tasks grouped by user story. Each story can be implemented and tested independently.

## Phase 3a: Server Foundation (US1 — Client Login)

- [ ] **[T1] [P1] [US1]** Add portal storage helpers to factory_server.py — functions to read/write `portal/client.json`, `portal/messages.json`, `portal/decisions.json`, `portal/activity.json` under each workspace dir. Auto-create portal/ dir if missing. (~30 lines)
  - File: `factory_server.py`
  - Verify: `python3 -c "import py_compile; py_compile.compile('factory_server.py', doraise=True)"`

- [ ] **[T2] [P1] [US1]** Add `POST /api/workspace/{id}/invite-client` endpoint — accepts {name, email}, generates token via `secrets.token_urlsafe(32)`, saves `portal/client.json` with {token, name, email, created}, returns {ok, token, portalUrl}. Add route in `do_POST`. (~25 lines)
  - File: `factory_server.py`
  - Verify: `curl -X POST http://localhost:3100/api/workspace/{id}/invite-client -H 'Content-Type: application/json' -d '{"name":"John Client","email":"john@example.com"}'`

- [ ] **[T3] [P1] [US1]** Add `GET /api/portal/{token}/auth` endpoint — validates token by scanning all workspace portal/client.json files, returns {valid, workspaceId, client} or {valid:false}. Add route in `do_GET` with `startswith('/api/portal/')`. (~20 lines)
  - File: `factory_server.py`
  - Verify: `curl http://localhost:3100/api/portal/{token}/auth`

- [ ] **[T4] [P1] [US1]** Serve `portal.html` and `portal.js` statically — add to `do_GET` fallthrough (existing static handler already serves from DIR, so just create the files). No code change needed if files are in the agentforce dir.
  - File: `factory_server.py` (verify static serving works)
  - Verify: `curl -s http://localhost:3100/portal.html | head -5`

## Phase 3b: Portal Client (US1 + US2 — Login + Dashboard)

- [ ] **[T5] [P?] [US1]** Create `portal.html` — standalone HTML shell with Green Touch branding (logo, CSS variables matching proposal engine), mobile-responsive viewport, loads `portal.js` externally. Empty `<div id="app">` for rendering. (~80 lines)
  - File: `portal.html`
  - Verify: Open in browser, see branded shell with loading state

- [ ] **[T6] [P1] [US1]** Create `portal.js` — auth check on load: read `?token=xxx` from URL, call `/api/portal/{token}/auth`. If invalid → render "Access Denied" screen. If valid → store workspaceId, render dashboard. (~60 lines)
  - File: `portal.js`
  - Verify: Open portal with valid token → see dashboard skeleton; open with bad token → see "Access Denied"

- [ ] **[T7] [P1] [US2]** Add `GET /api/portal/{token}/dashboard` endpoint — returns {project, team, stats, activity}. Stats: budget, progress, openItems count, nextMilestone. Activity: latest 10 from portal/activity.json. (~30 lines)
  - File: `factory_server.py`
  - Verify: `curl http://localhost:3100/api/portal/{token}/dashboard`

- [ ] **[T8] [P1] [US2]** Build dashboard view in portal.js — render project name, status badge, progress bar, 4 stat cards, team section (photos/names/roles), activity feed. Mobile-responsive grid. (~80 lines)
  - File: `portal.js`
  - Verify: Browser snapshot shows dashboard with all sections

## Phase 3c: Smart Messaging (US3)

- [ ] **[T9] [P?] [US3]** Add `GET /api/portal/{token}/messages` and `POST /api/portal/{token}/messages` endpoints — GET returns message list. POST accepts {category, text}, routes to correct team member via category→role mapping, saves to messages.json, adds activity entry, returns {ok, routedTo}. (~40 lines)
  - File: `factory_server.py`
  - Verify: `curl -X POST http://localhost:3100/api/portal/{token}/messages -H 'Content-Type: application/json' -d '{"category":"Schedule","text":"When does electrical start?"}'`

- [ ] **[T10] [P?] [US3]** Build message composer in portal.js — 6 category buttons, text area, send button. On send → POST to messages API → show confirmation with "Routed to: {name}". Also show message history below. (~80 lines)
  - File: `portal.js`
  - Verify: Select "Schedule", type message, send → see "Routed to: Sam Ricks"

## Phase 3d: Decisions (US5)

- [ ] **[T11] [P?] [US5]** Add decision endpoints — `GET /api/portal/{token}/decisions`, `POST /api/portal/{token}/decisions/{id}/approve`, `POST /api/portal/{token}/decisions/{id}/reject`. Decisions stored in portal/decisions.json. Approve/reject updates status + adds activity. (~40 lines)
  - File: `factory_server.py`
  - Verify: `curl http://localhost:3100/api/portal/{token}/decisions`

- [ ] **[T12] [P?] [US5]** Build decisions view in portal.js — list pending decisions with details and approve/reject buttons. Empty state: "No decisions pending — you're all caught up!" On approve/reject → POST → refresh list. (~60 lines)
  - File: `portal.js`
  - Verify: Create test decision via API → open portal → approve it → see "Approved" status

## Phase 3e: Photos & Documents (US4)

- [ ] **[T13] [P?] [US4]** Build photos + documents views in portal.js — reuse existing `/api/uploads` endpoint to list files. Gallery grid for images (png/jpg/gif/webp), document list for PDFs/docs. Empty states. (~50 lines)
  - File: `portal.js`
  - Verify: Upload a photo via proposal engine → open portal → see it in Photos tab

## Phase 3f: Admin Integration

- [ ] **[T14] [P?] [US1]** Add "Invite Client" button to workspace detail view in proposal-app.js — on `openWorkspace()`, add a button that prompts for client name + email → POST to invite endpoint → shows portal URL to share. (~20 lines)
  - File: `proposal-app.js`
  - Verify: Open workspace → click "Invite Client" → enter name/email → see portal URL

## Phase 3g: Integration Test

- [ ] **[T15] [P1] [ALL]** Full end-to-end test — restart server, create workspace, invite client, open portal, verify dashboard + messages + decisions + photos all work. Test with invalid token. Test mobile viewport.
  - Verify: Browser snapshot of each portal tab, console errors clean
