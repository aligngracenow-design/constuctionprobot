# Feature Specification: Client Portal MVP

**Feature Branch**: `003-client-portal`

**Created**: 2026-07-24

**Status**: Draft

**Input**: User description: "Phase 3 of the Project Organization Engine — give clients a secure portal to view their project, message the team, and approve decisions."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Client Login via Secure Link (Priority: P1)

A client receives an email with a secure portal link containing a unique token. Clicking the link opens their project portal — no password to remember, no registration form. The token authenticates them and shows only their project.

**Why this priority**: Without authentication, nothing else in the portal works. This is the front door.

**Independent Test**: Generate a portal link for a workspace, open it in a browser, verify the client sees their project dashboard and nothing else.

**Acceptance Scenarios**:

1. **Given** a workspace exists with team assignments, **When** an admin clicks "Invite Client" and enters an email, **Then** a unique portal token is generated and a portal URL is created
2. **Given** a portal URL with valid token, **When** the client opens it in a browser, **Then** they see their project dashboard with project name, status, and team
3. **Given** a portal URL with an invalid or expired token, **When** the client opens it, **Then** they see an "Access Denied" message

---

### User Story 2 - Client Dashboard (Priority: P1)

After logging in, the client sees a dashboard with project status, progress percentage, key stats (budget health, open RFIs, upcoming milestones), and recent activity. This is the landing page every time they open the portal.

**Why this priority**: This is the core value — "what's happening with my project?" Answered at a glance.

**Independent Test**: Open the portal, verify dashboard renders with project stats, progress bar, and activity feed.

**Acceptance Scenarios**:

1. **Given** a client is authenticated, **When** the portal loads, **Then** they see project name, status badge, progress bar, and 4 stat cards (budget, schedule, open items, next milestone)
2. **Given** a client is authenticated, **When** they scroll down, **Then** they see a recent activity feed (latest 10 events: status changes, new photos, messages, approvals)
3. **Given** the project has team assignments, **When** the dashboard renders, **Then** the "Your Team" section shows assigned team members with photos/names/roles

---

### User Story 3 - Message Team with Smart Routing (Priority: P2)

The client clicks "Message Team" and is asked: "What's this about?" with categories (General, Schedule, Budget, Safety, Quality, Change Order). The message is routed to the correct team member based on role — schedule → Superintendent, budget → Accounting/PM, safety → Safety Officer, general → PM. The routed team member gets a notification.

**Why this priority**: This is the competitive moat — no other contractor software routes client messages to the right person automatically based on the org chart.

**Independent Test**: Open portal, click "Message Team", pick a category, type a message, verify it's routed to the correct team member and saved.

**Acceptance Scenarios**:

1. **Given** a client is authenticated, **When** they click "Message Team", **Then** they see 6 category buttons (General, Schedule, Budget, Safety, Quality, Change Order)
2. **Given** the client selected "Schedule", **When** they type a message and send, **Then** the message is saved with category "Schedule" and routed to the Superintendent (or PM if no Superintendent assigned)
3. **Given** the client selected "Budget", **When** they type a message and send, **Then** the message is routed to the PM (or Accounting if assigned)
4. **Given** messages exist, **When** the client opens "Message History", **Then** they see all messages with timestamps, categories, and which team member was routed

---

### User Story 4 - View Photos & Documents (Priority: P3)

The client can view site photos and project documents uploaded by the team. A simple gallery shows thumbnails with dates. Documents (PDFs, drawings) are listed with download links.

**Why this priority**: Clients want to see progress visually. Photos build trust. But this requires existing upload infrastructure — reuse the factory server's upload endpoint.

**Independent Test**: Upload a photo to the workspace, open portal, verify it appears in the gallery.

**Acceptance Scenarios**:

1. **Given** the team has uploaded photos to the workspace, **When** the client clicks "Photos", **Then** they see a gallery grid of thumbnails with dates
2. **Given** the team has uploaded documents, **When** the client clicks "Documents", **Then** they see a list with file names, sizes, and download buttons
3. **Given** no photos or documents exist, **When** the client opens those tabs, **Then** they see a friendly empty state

---

### User Story 5 - Approve Decisions (Priority: P3)

The client sees pending decisions (change orders, material selections, schedule changes) and can approve or reject them. Each decision shows the details, the requesting team member, and approve/reject buttons.

**Why this priority**: Approval workflows close the loop — the client isn't just watching, they're participating. But this is P3 because the portal is valuable even without it.

**Independent Test**: Create a pending decision via API, open portal, verify it shows in the Decisions tab, approve it, verify status changes.

**Acceptance Scenarios**:

1. **Given** pending decisions exist for the project, **When** the client opens "Decisions", **Then** they see a list of pending items with details and approve/reject buttons
2. **Given** the client clicks "Approve" on a decision, **When** the page refreshes, **Then** the decision shows as "Approved" with timestamp
3. **Given** no pending decisions exist, **When** the client opens "Decisions", **Then** they see "No decisions pending — you're all caught up!"

---

## Requirements

### Functional Requirements

1. **Token-based auth**: Each client gets a unique, unguessable token (secrets.token_urlsafe). Token is passed as URL param (?token=xxx). No passwords.
2. **Single-project scope**: A portal token is tied to exactly one workspace. No cross-project visibility.
3. **Smart message routing**: Category → role mapping:
   - General → Project Manager
   - Schedule → Superintendent (fallback: PM)
   - Budget → Project Manager (fallback: Accounting)
   - Safety → Safety Officer (fallback: PM)
   - Quality → Superintendent (fallback: PM)
   - Change Order → Project Manager
4. **Admin invite flow**: From a workspace detail page, admin enters client email → generates token → displays portal URL
5. **Client-facing views**: Dashboard, Team, Messages, Photos, Documents, Decisions
6. **Activity feed**: Dashboard shows latest 10 events (messages, approvals, status changes, uploads)

### Non-Functional Requirements

1. **Single-file portal**: `portal.html` is a standalone HTML file loading external JS (matching proposal engine architecture). No build tools.
2. **Reuses factory_server.py**: All API endpoints extend the existing server. No new services.
3. **Ponytail compliance**: YAGNI → reuse existing upload endpoint, existing workspace API, existing team data. No new deps.
4. **Branding**: Portal uses Green Touch Builders brand (logo, colors, fonts) matching the proposal engine.
5. **Mobile-friendly**: Portal must work on a phone — clients will check it from their mobile.

### API Endpoints (New)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/portal/{token}/auth` | GET | Validate token, return workspace ID + client info |
| `/api/portal/{token}/dashboard` | GET | Get dashboard data (project, team, stats, activity) |
| `/api/portal/{token}/messages` | GET | Get all messages for this project |
| `/api/portal/{token}/messages` | POST | Send a message (with category for routing) |
| `/api/portal/{token}/decisions` | GET | Get pending decisions |
| `/api/portal/{token}/decisions/{id}/approve` | POST | Approve a decision |
| `/api/portal/{token}/decisions/{id}/reject` | POST | Reject a decision |
| `/api/workspace/{id}/invite-client` | POST | Generate portal token for a client (admin side) |

### Storage

```
data/projects/{workspace-id}/
├── project.json        # Existing
├── team.json           # Existing
├── brain/              # Existing
├── portal/
│   ├── client.json     # Client name, email, token, created
│   ├── messages.json   # Array of {id, from, category, text, routedTo, timestamp}
│   ├── decisions.json  # Array of {id, title, details, requestedBy, status, timestamp}
│   └── activity.json   # Array of {type, text, timestamp}
```

## Success Criteria

- [ ] Admin can invite a client from any workspace → generates a portal URL
- [ ] Client opens portal URL → sees their project dashboard (not anyone else's)
- [ ] Client can send a message → it's routed to the correct team member by category
- [ ] Client can view photos and documents uploaded to the workspace
- [ ] Client can approve/reject pending decisions
- [ ] Portal works on mobile (responsive CSS)
- [ ] No passwords, no registration — token in URL is the only auth
- [ ] Invalid token shows access denied
