# Spec: Permissions + Smart Notifications

**Feature**: Phase 4 — Role-based access for internal staff + smart notification routing with hierarchy-aware escalation.
**Input**: Design documents from `/specs/003-client-portal/` (Phase 3 complete).

## Problem

Phase 3 gave clients a portal. But internal staff (Graham, Paul, Ryan, Sam, etc.) have no way to log in and see what's routed to them. Messages get routed to a person by name, but that person has no dashboard, no notification, and no way to respond. Decisions get approved by clients but nobody on the team gets notified. If the Superintendent ignores a Schedule message, there's no escalation to the PM.

## User Stories

### US1 — Staff Login (P1)
**As a** Green Touch team member  
**I want** to log into the portal with my own link  
**So that** I see messages and decisions routed specifically to me

**Acceptance:**
- Admin invites staff from workspace detail (like client invite, but picks a team role)
- Staff gets a portal URL with a token
- Staff opens portal → sees a staff dashboard (not client dashboard)
- Staff sees only messages routed to them (by name match)
- Invalid token → access denied (same as client)

### US2 — Role-Based Views (P1)
**As a** staff member with a specific role (Superintendent, PM, etc.)  
**I want** to see only what's relevant to my role  
**So that** I'm not overwhelmed with everything

**Acceptance:**
- Staff dashboard shows: messages routed to me, pending decisions for my role, project stats
- PM/Executive roles see ALL messages + decisions (oversight)
- Superintendent sees Schedule + Safety + Quality messages only
- Client portal unchanged (clients still see their own view)

### US3 — Smart Notifications (P2)
**As a** team member  
**I want** to get notified when something needs my attention  
**So that** I don't have to constantly check the portal

**Acceptance:**
- When a client sends a message → notification created for routed team member
- When a client approves/rejects a decision → notification for PM
- Notifications stored in portal/notifications.json
- Bell icon in portal header with unread count
- Notification list view (click bell → dropdown)
- Mark as read on click

### US4 — Hierarchy Escalation (P2)
**As a** project executive  
**I want** unresolved items to escalate up the chain  
**So that** nothing falls through the cracks

**Acceptance:**
- Messages marked "unresolved" after 24h (configurable) → escalate to next level
- Escalation chain: Foreman → Superintendent → PM → Construction Mgr → Executive
- Safety messages escalate faster (4h) and always CC the Executive
- Escalation creates a new notification for the next-level person
- Dashboard shows "escalated" badge on old unresolved items

## API Contracts

### Staff Auth
- `POST /api/workspace/{id}/invite-staff` — body: {roleId, name, email} → {ok, token, portalUrl}
- `GET /api/portal/{token}/auth` — extended: returns {valid, role: 'staff'|'client', workspaceId, user}

### Staff Dashboard
- `GET /api/portal/{token}/dashboard` — extended: if staff, returns messages filtered by role/name + role-scoped decisions

### Notifications
- `GET /api/portal/{token}/notifications` — {notifications: [...], unreadCount: N}
- `POST /api/portal/{token}/notifications/{id}/read` — mark as read

### Escalation (server-side, triggered on dashboard load)
- On dashboard GET: check for unresolved messages older than threshold → create escalation notifications

## Success Criteria
1. Admin invites Ryan (PM) as staff → Ryan opens portal → sees all messages + decisions
2. Admin invites Sam (Superintendent) → Sam sees only Schedule/Safety/Quality messages routed to him
3. Client sends message → Sam gets notification (bell icon shows "1")
4. Sam doesn't read it for 24h → escalates to PM (Ryan gets notification)
5. Safety message doesn't get read for 4h → escalates + notifies Executive
6. Client portal still works exactly as before (no regression)

## Non-Goals
- No email/SMS delivery (notifications are in-app only for now)
- No real-time WebSocket (polling on page load is fine)
- No separate staff login page (same portal.html, role-adaptive rendering)
