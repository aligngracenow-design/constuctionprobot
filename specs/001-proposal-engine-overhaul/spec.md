# Feature Specification: Proposal Engine Overhaul

**Feature Branch**: `001-proposal-engine-overhaul`

**Created**: 2026-07-21

**Status**: Draft

**Input**: User description: "Initialize a spec-driven overhaul for the proposal engine — professional logo, all data editable, uploads integrated, templates editable, bios corrected, everything functioning end-to-end"

## User Scenarios & Testing

### User Story 1 — Build & Send a Client Proposal (Priority: P1)

A Green Touch project manager opens the proposal engine, selects a project from the pipeline, generates a full 21-page proposal with matching team bios and experience, sees their company letterhead on the cover, and downloads a PDF ready to send to the client.

**Why this priority**: This is the core value proposition — turning pipeline projects into client-ready proposals.

**Independent Test**: Select National Theatre Precon → Full Proposal → Generate → View cover page shows letterhead photo → All 21 pages render → PDF downloads.

**Acceptance Scenarios**:

1. **Given** a project in the pipeline, **When** user selects it and clicks Generate, **Then** a complete proposal renders with cover, team, budget, and legal sections
2. **Given** a generated proposal, **When** user clicks Download PDF, **Then** a print-ready PDF is produced with the letterhead on page 1
3. **Given** a generated proposal, **When** user views the org chart page, **Then** all team members show correct names and roles (Kavros not Cavros, Ryan as Tech Director not PM)

---

### User Story 2 — Edit Any Data In-Place (Priority: P1)

A Green Touch owner opens the Team tab, clicks Edit, updates Ryan's bio to include new business lines, toggles a template page from optional to required, saves changes, and refreshes — all changes persist.

**Why this priority**: Without live editing, every change requires a developer to modify source code.

**Independent Test**: Edit Ryan's bio → Save → Reload page → Bio still shows edit.

**Acceptance Scenarios**:

1. **Given** the Team tab, **When** user clicks Edit and modifies any field, **Then** clicking Save persists changes to server
2. **Given** the Templates tab, **When** user clicks Edit and changes a template's required flag, **Then** change persists after reload
3. **Given** the Dashboard, **When** user edits services/sectors/clients inline, **Then** Save writes changes permanently

---

### User Story 3 — Upload & Use Brand Assets (Priority: P2)

A Green Touch team member drags a new letterhead photo into the Dashboard upload zone, uploads it, and it immediately appears as the header logo and cover page letterhead on all proposals.

**Why this priority**: Brand assets change; the engine must adapt without code changes.

**Independent Test**: Upload a new PNG → Verify it shows in header → Generate proposal → Cover page uses new logo.

**Acceptance Scenarios**:

1. **Given** the Dashboard upload zone, **When** user drops an image, **Then** it appears in the upload gallery
2. **Given** an uploaded image, **When** user replaces logo reference, **Then** header and cover page use the new image

---

### Edge Cases

- What happens when the upload directory is empty? → Gallery shows "No files yet"
- What happens when saved JSON is corrupted? → Fall back to built-in defaults from proposal-data.js
- What happens when a template is removed that's referenced by a proposal? → Proposal still renders with remaining templates
- What happens when the server restarts? → Saved data reloads from JSON; uploaded files persist

## Requirements

### Functional Requirements

- **FR-001**: System MUST display the uploaded company letterhead as the header logo on the proposal engine UI
- **FR-002**: System MUST display the uploaded company letterhead on generated proposal cover pages
- **FR-003**: System MUST allow inline editing of all team member fields (name, role, bio, certs, specialties, projects, capability statement)
- **FR-004**: System MUST allow inline editing of all template pages (number, name, category, required flag)
- **FR-005**: System MUST support adding new templates and removing existing ones
- **FR-006**: System MUST allow inline editing of company info (services, sectors, clients)
- **FR-007**: System MUST allow inline editing of project pipeline data (name, client, budget, status, etc.)
- **FR-008**: System MUST allow inline editing of proposal records and experience portfolio
- **FR-009**: System MUST persist all edited data to server-side JSON storage via API
- **FR-010**: System MUST reload persisted data on page load, falling back to built-in defaults
- **FR-011**: System MUST provide drag-and-drop file upload on the Dashboard
- **FR-012**: System MUST serve uploaded files via URL for use in proposals
- **FR-013**: Team bios MUST show correct names: Patrick Kavros (not Cavros), Paul Morris (not just "Paul"), Ryan Williams (not just "Ryan")
- **FR-014**: Ryan's bio MUST reflect his actual role: Director of Technology & Business Development with no Project Manager reference
- **FR-015**: Ryan's bio MUST mention Allstate claims pipeline and Baltimore operations
- **FR-016**: Paul's bio MUST indicate he is a partner alongside Graham Morris
- **FR-017**: The organizational chart in generated proposals MUST reflect corrected names and roles
- **FR-018**: System MUST generate 21-page proposals with matching team assignments and experience

### Key Entities

- **Team Member**: Name, role, years experience, education, bio, certifications, specialties, current projects, capability statement
- **Template Page**: Page number, name, category, required/optional flag
- **Project**: Name, client, type, budget, square footage, status, completion percent, qualification score, due date
- **Proposal**: Number, project, amount, preset type, status, matched experience references
- **Experience Record**: Project name, client, value, type, year completed
- **Uploaded File**: Name, size, URL path, stored on server filesystem

## Success Criteria

### Measurable Outcomes

- **SC-001**: All 20 baseline fixes remain intact after overhaul (verified by automated checklist)
- **SC-002**: User can edit and save any data field in under 10 seconds (click Edit → type → Save)
- **SC-003**: Uploaded images appear in proposals within 5 seconds of upload completion
- **SC-004**: Generated proposal renders all 21 pages with corrected bios and letterhead in under 3 seconds
- **SC-005**: Data survives server restart (reload page → all edits present)
- **SC-006**: Zero instances of "Cavros", "Ryan" alone, or "Paul" alone in any rendered output

## Assumptions

- Existing factory_server.py with its API infrastructure remains the backend
- OpenRouter API key remains available server-side (never exposed to client)
- The Cloudflare tunnel provides public access; URL may rotate on restart
- Single-file HTML architecture is preserved for deployment simplicity
- Browser supports modern JS (fetch, FormData, template literals, CSS custom properties)
- Proposal engine is accessed by authorized Green Touch team members only
