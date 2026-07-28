# GreenTouch.Pro — Project Organization Engine

> **Status**: Plan / Design Phase  
> **Competitive Moat**: No contractor software manages the *human relationships* around a project automatically.

---

## The Core Insight

Procore, Buildertrend, Monday — they manage **projects**. GreenTouch.Pro manages **people + projects together**. When a proposal wins, it doesn't die as a PDF. It becomes the project's organizational structure, team assignments, client portal, and AI twin — all automatically.

---

## Architecture Overview

```
                    MURVIS (Master AI)
                         │
         ┌───────────────┼───────────────┐
         │               │               │
    GreenTouch      AgentForce      Ryan's OS
    (Construction)  (AI Workforce)  (Personal)
         │
    ┌────┴────┐
    │         │
  Project   Project
  Brain     Team
    │         │
    └────┬────┘
         │
    Client Portal
         │
    Project AI Agent
```

---

## Flow: Proposal → Project

```
1. Proposal Generated (existing engine)
         │
2. Client Signs / Wins
         │
3. One Click: "Create Project Workspace"
         │
4. Automatically Created:
   ├── Project Brain (docs, drawings, RFIs, photos)
   ├── Project Team (org chart from proposal)
   ├── Client Portal (secure, role-based)
   └── Project AI Agent (dedicated, isolated)
```

---

## Feature: Team Builder

Drag staff into roles. No typing — just assign.

```
┌─────────────────────────────────────────┐
│  BUILD PROJECT TEAM                     │
│                                         │
│  Executive Sponsor                      │
│  ┌─────────────────────────────────┐    │
│  │ Pat Kavros                  [▼] │    │
│  └─────────────────────────────────┘    │
│                                         │
│  Project Manager                        │
│  ┌─────────────────────────────────┐    │
│  │ Ryan Williams                [▼]│    │
│  └─────────────────────────────────┘    │
│                                         │
│  Superintendent                         │
│  ┌─────────────────────────────────┐    │
│  │ Mike Jones                   [▼]│    │
│  └─────────────────────────────────┘    │
│                                         │
│  Accounting                             │
│  ┌─────────────────────────────────┐    │
│  │ Sarah Green                  [▼]│    │
│  └─────────────────────────────────┘    │
│                                         │
│  Safety Officer                         │
│  ┌─────────────────────────────────┐    │
│  │ David Black                  [▼]│    │
│  └─────────────────────────────────┘    │
│                                         │
│  [+ Add Role]                           │
│                                         │
│  [Save Team]  [Print for Proposal]      │
└─────────────────────────────────────────┘
```

---

## Feature: Hierarchy & Smart Notifications

Every role has a level. Murvis routes notifications accordingly.

```
Level 1: Executive (Owner, Sponsor)
         → Only notified on CRITICAL issues
         → Weekly summary

Level 2: Project Manager
         → All decisions, approvals, delays
         → Daily digest

Level 3: Assistant PM / Superintendent
         → Task updates, RFIs, inspections
         → Real-time

Level 4: Foremen, Subcontractors
         → Assigned tasks, schedule changes
         → Morning briefing
```

**Example flow:**  
Foreman reports issue → Superintendent notified → PM gets summary → Executive only if CRITICAL

---

## Feature: Client Point of Contact (in Proposal)

Every proposal includes a "Your GreenTouch Team" page:

```
┌────────────────────────────────────────────┐
│         YOUR GREEN TOUCH TEAM              │
│                                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │          │  │          │  │          │ │
│  │  Photo   │  │  Photo   │  │  Photo   │ │
│  │          │  │          │  │          │ │
│  │Pat Kavros│  │Paul Morris│  │Ryan      │ │
│  │Executive │  │Construction│ │Project   │ │
│  │Sponsor   │  │Manager    │  │Manager   │ │
│  │          │  │          │  │          │ │
│  └──────────┘  └──────────┘  └──────────┘ │
│                                            │
│  ┌──────────┐  ┌──────────┐               │
│  │          │  │          │               │
│  │  Photo   │  │  Photo   │               │
│  │          │  │          │               │
│  │Mike Jones│  │Sarah Green│              │
│  │Field     │  │Accounting │              │
│  │Super     │  │          │               │
│  │          │  │          │               │
│  └──────────┘  └──────────┘               │
│                                            │
│  📞 Emergency: 24/7 Hotline               │
│  📧 General: contact@greentouch.pro       │
└────────────────────────────────────────────┘
```

---

## Feature: Client Portal

```
portal.greentouch.pro → Client Login → Dashboard

┌──────────────────────────────────────────────┐
│  School Renovation              Status: 92%  │
│                                              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Today    │ │ Tomorrow │ │ Budget   │     │
│  │ 3 drywall│ │ Elect.   │ │ Healthy  │     │
│  │ rooms    │ │ inspect. │ │          │     │
│  └──────────┘ └──────────┘ └──────────┘     │
│                                              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│  │ Open RFIs│ │ Decisions│ │ Completion│    │
│  │    2     │ │ Pending 1│ │ Oct 18   │     │
│  └──────────┘ └──────────┘ └──────────┘     │
│                                              │
│  ┌──────────┐ ┌──────────┐                  │
│  │ Photos   │ │ Documents│                  │
│  │   142    │ │    53    │                  │
│  └──────────┘ └──────────┘                  │
│                                              │
│  [Message Team]  [View Drawings]  [Approve]  │
└──────────────────────────────────────────────┘
```

**Smart routing:** Click "Message Team" → Murvis asks: "Project Manager / Accounting / Scheduling / Safety / General?" → Routes to correct person.

---

## Feature: Role-Based Permissions

### Client-Side
| Role | Sees |
|------|------|
| Owner | Everything |
| Architect | Drawings, RFIs, Submittals |
| Inspector | Inspections only |
| Accounting | Invoices only |
| Tenant | Progress only |

### Internal
| Role | Sees |
|------|------|
| Accounting | Billing, Payments (NOT HR) |
| Estimator | Estimates, Change Orders (NOT Payroll) |
| Foreman | Tasks, Drawings, Photos (NOT Profit) |
| PM | Everything for their project |
| Executive | All projects, financials, summaries |

---

## Feature: Digital Twin — Project AI Agent

Each project gets its own isolated AI agent:

```
Project AI Agent: "School Renovation"

Knows:
├── All drawings & specs
├── All RFIs & responses
├── All meeting notes
├── All photos
├── Schedule & milestones
├── Budget & change orders
├── Team structure & contacts
├── Client preferences

Answers:
├── "What's delaying the electrical inspection?"
├── "Show me all approved change orders"
├── "What did we promise the client last week?"
├── "Who needs to approve this submittal?"
├── "Are we on budget?"

Escalates:
├── Over-budget → PM
├── Schedule slip → Superintendent
├── Safety incident → Executive
└── Client complaint → All
```

---

## Technical Architecture

```
┌─────────────────────────────────────────────────────┐
│                  factory_server.py                   │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ Proposal │  │  Team    │  │  Client Portal   │  │
│  │ Engine   │  │ Builder  │  │  (new)           │  │
│  │(existing)│  │  (new)   │  │                  │  │
│  └──────────┘  └──────────┘  └──────────────────┘  │
│                                                     │
│  ┌──────────────────────────────────────────────┐   │
│  │           Murvis Organization Graph           │   │
│  │  Project → Client → Building → Contacts →    │   │
│  │  Decisions → Meetings → Photos → Team →      │   │
│  │  RFIs → Change Orders → Inspections          │   │
│  └──────────────────────────────────────────────┘   │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐  │
│  │ Hermes   │  │ Project  │  │  Notification    │  │
│  │ Profiles │  │ AI Agent │  │  Engine (new)    │  │
│  │(existing)│  │  (new)   │  │                  │  │
│  └──────────┘  └──────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────┘
```

### New API Endpoints
| Endpoint | Purpose |
|----------|---------|
| `POST /api/project/create` | Create project workspace from won proposal |
| `GET /api/project/{id}/team` | Get project team structure |
| `PUT /api/project/{id}/team` | Update team assignments |
| `POST /api/project/{id}/invite-client` | Invite client to portal |
| `GET /api/portal/{id}/dashboard` | Client dashboard data |
| `POST /api/portal/{id}/message` | Client → Team message (routed) |
| `GET /api/graph/project/{id}` | Project organization graph |

### Storage
```
data/
├── projects/
│   └── {project-id}/
│       ├── project.json       # Project metadata
│       ├── team.json          # Team assignments
│       ├── client.json        # Client info + permissions
│       ├── brain/             # Project knowledge base
│       └── portal/            # Client-facing content
```

---

## Implementation Phases

### Phase 1: Team Builder in Proposals (Week 1)
- Add team assignment UI to proposal builder
- Team members pulled from existing staff database
- "Your GreenTouch Team" page added to proposals
- Drag-to-assign roles

### Phase 2: Project Workspace (Week 2)
- "Create Project" button on won proposals
- Auto-generate project structure from proposal data
- Project brain (file store + basic metadata)
- Team hierarchy stored per project

### Phase 3: Client Portal MVP (Week 3)
- Client invite flow (email with secure link)
- Basic dashboard (progress, photos, documents)
- "Message Team" with smart routing
- Simple authentication (token-based)

### Phase 4: Permissions & Notifications (Week 4)
- Role-based access for internal + client
- Notification routing based on hierarchy
- Smart escalations

### Phase 5: Digital Twin AI Agent (Week 5)
- Project-specific AI agent (isolated Hermes profile)
- Connected to project brain
- Answers project-specific questions
- Escalation rules
