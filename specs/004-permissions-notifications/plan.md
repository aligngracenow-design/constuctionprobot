# Plan: Permissions + Smart Notifications

**Spec**: `/specs/004-permissions-notifications/spec.md`

## Tech Context
- **Server**: `factory_server.py` (Python http.server, single file, 2900+ lines)
- **Portal client**: `portal.html` + `portal.js` (external JS pattern from Phase 3)
- **Storage**: File-based JSON under `data/projects/{wid}/portal/`
- **Auth**: Token-based (secrets.token_urlsafe), token in URL `?token=xxx`

## Architecture

### Staff Auth (extends Phase 3 token system)
Phase 3 stores one `portal/client.json` per workspace. Phase 4 adds `portal/staff.json` — an array of staff tokens. The `_portal_find_by_token` helper scans both files.

```
portal/
├── client.json       # Phase 3 — single client token
├── staff.json        # Phase 4 — array of staff tokens [{token, roleId, name, email}]
├── messages.json     # Phase 3 — all messages
├── decisions.json    # Phase 3 — all decisions
├── activity.json     # Phase 3 — activity feed
└── notifications.json # Phase 4 — notifications per user
```

### Role-Based Permissions
| Role | Messages Visible | Decisions Visible |
|------|-----------------|-------------------|
| Executive (L1) | All | All |
| Construction Mgr (L2) | All | All |
| Project Manager (L2) | All | All |
| Superintendent (L3) | Schedule, Safety, Quality | All assigned |
| Safety Officer (L4) | Safety only | Safety-related |
| Estimator (L4) | Budget only | Budget-related |
| Foreman (L5) | Schedule, Quality | None |
| Client | All (their own) | All (their own) |

### Notification Engine
- **Trigger points**: message posted, decision resolved, escalation fired
- **Storage**: `portal/notifications.json` — array of {id, user, type, text, read, timestamp, sourceId}
- **Delivery**: in-app only (bell icon, polling on dashboard load)
- **Escalation**: checked on dashboard GET (lazy, no background thread)

### Escalation Chain
```
Foreman (L5) → Superintendent (L3) → PM (L2) → Construction Mgr (L2) → Executive (L1)
```
- Standard timeout: 24h
- Safety timeout: 4h (escalates faster + always CCs Executive)
- Escalation = create new notification for next-level person + mark original as "escalated"

## Constitution Check
- ✅ I. Single-File Deployable — portal.js stays one file, server stays one file
- ✅ II. Editable In-Place — admin invites staff from workspace UI
- ✅ III. Brand Consistency — same portal shell, same CSS
- ✅ IV. Proposal as Product — no impact
- ✅ V. Keep What Works — extends Phase 3 endpoints, doesn't replace them

## Implementation Order
1. **P4a**: Staff auth (staff.json, invite-staff endpoint, extend token lookup)
2. **P4b**: Role-based dashboard (filter messages/decisions by role)
3. **P4c**: Notifications (storage, wire triggers, bell icon UI)
4. **P4d**: Escalation engine (hierarchy chain, timeout check on dashboard load)
5. **P4e**: Admin integration (invite-staff button on workspace detail) + end-to-end test

## Structure
- `factory_server.py` — add staff endpoints, notification endpoints, escalation logic
- `portal.js` — add staff dashboard rendering, notification bell, role-based filtering
- `proposal-app.js` — add "Invite Staff" button next to "Invite Client"
