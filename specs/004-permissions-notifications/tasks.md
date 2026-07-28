# Tasks: Permissions + Smart Notifications

**Input**: Design documents from `/specs/004-permissions-notifications/`
**Prerequisites**: Phase 3 complete (portal.html, portal.js, portal endpoints in factory_server.py)

## Phase 4a: Staff Auth (US1)

- [ ] **[T1] [P1] [US1]** Extend `_portal_find_by_token` to also scan `portal/staff.json` — returns (wid, user, role) where role is 'staff' or 'client'. Staff user object includes {token, roleId, name, email}. (~20 lines)
  - File: `factory_server.py`
  - Verify: `python3 -c "import py_compile; py_compile.compile('factory_server.py', doraise=True)"`

- [ ] **[T2] [P1] [US1]** Add `POST /api/workspace/{id}/invite-staff` endpoint — accepts {roleId, name, email}, looks up role label from team.json, generates token, appends to staff.json array, returns {ok, token, portalUrl}. (~25 lines)
  - File: `factory_server.py`
  - Verify: `curl -X POST http://localhost:3100/api/workspace/peterson-restaurant-concept-a9091f/invite-staff -H 'Content-Type: application/json' -d '{"roleId":"superintendent","name":"Sam Ricks","email":"sam@gt.com"}'`

- [ ] **[T3] [P1] [US1]** Extend `GET /api/portal/{token}/auth` to return `role` field ('staff' or 'client') and `user` object (includes roleId for staff). (~5 lines)
  - File: `factory_server.py`
  - Verify: `curl http://localhost:3100/api/portal/{staffToken}/auth` → response has `role: "staff"`

## Phase 4b: Role-Based Dashboard (US2)

- [ ] **[T4] [P1] [US2]** Extend `GET /api/portal/{token}/dashboard` — if staff: filter messages by role permissions (PM/Exec see all, Super sees Schedule/Safety/Quality, etc.), return `myMessages` and `myDecisions` arrays. Return `role` and `roleId` in response. (~40 lines)
  - File: `factory_server.py`
  - Verify: `curl http://localhost:3100/api/portal/{staffToken}/dashboard` → filtered messages

- [ ] **[T5] [P1] [US2]** Add staff dashboard rendering in portal.js — if `PORTAL.role === 'staff'`, render staff dashboard: "Welcome, {name}" + role badge, my messages list, my pending decisions, project stats. Different tab set for staff (no "Message Your Team" composer — staff see a response/reply form instead). (~80 lines)
  - File: `portal.js`
  - Verify: Open portal with staff token → see staff dashboard with role-filtered content

## Phase 4c: Smart Notifications (US3)

- [ ] **[T6] [P2] [US3]** Add notification storage helpers — `_portal_add_notification(wid, user, type, text, sourceId)` and `_portal_get_notifications(wid, user)`. Store in `portal/notifications.json` as array. (~20 lines)
  - File: `factory_server.py`
  - Verify: Compile check

- [ ] **[T7] [P2] [US3]** Wire notification triggers — in `handle_portal_messages_post`: create notification for routedTo team member. In `handle_portal_decision_action`: create notification for PM role. (~10 lines)
  - File: `factory_server.py`
  - Verify: Send message as client → check notifications.json has entry for routed staff

- [ ] **[T8] [P2] [US3]** Add `GET /api/portal/{token}/notifications` and `POST /api/portal/{token}/notifications/{id}/read` endpoints. (~25 lines)
  - File: `factory_server.py`
  - Verify: `curl http://localhost:3100/api/portal/{token}/notifications` → {notifications, unreadCount}

- [ ] **[T9] [P2] [US3]** Add notification bell to portal.js — bell icon in header with unread count badge. Click → dropdown notification list. Click notification → mark as read + navigate to relevant tab. Poll on dashboard load. (~60 lines)
  - File: `portal.js`
  - Verify: Send message as client → open staff portal → bell shows "1" → click → see notification

## Phase 4d: Hierarchy Escalation (US4)

- [ ] **[T10] [P2] [US4]** Add escalation check function `_portal_check_escalations(wid)` — called on dashboard GET. For each message in messages.json without a "resolved" flag: if older than threshold (24h standard, 4h safety) and not already escalated, create escalation notification for next-level person. Mark message as escalated. (~40 lines)
  - File: `factory_server.py`
  - Verify: Create old message → load dashboard → check notifications.json has escalation entry

- [ ] **[T11] [P2] [US4]** Add escalation chain helper — `_portal_next_escalation_role(wid, roleId)` returns the next role up the chain. Safety escalations always include Executive. (~15 lines)
  - File: `factory_server.py`
  - Verify: Compile check

## Phase 4e: Admin Integration + Test

- [ ] **[T12] [P1] [US1]** Add "Invite Staff" button to workspace detail in proposal-app.js — next to "Invite Client". Prompts for role (dropdown from team.json unassigned roles) + name + email → POST to invite-staff → shows portal URL. (~25 lines)
  - File: `proposal-app.js`
  - Verify: Open workspace → click "Invite Staff" → select role → see portal URL

- [ ] **[T13] [P1] [ALL]** Full end-to-end test — restart server, invite staff (PM + Superintendent), open both portals, send message as client, verify notifications appear, test escalation with backdated message, verify client portal still works (no regression).
  - Verify: Browser snapshots of staff portal, notification bell, escalated message badge
