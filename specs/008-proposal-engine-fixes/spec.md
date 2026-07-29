# Spec 008 — Proposal Engine & Contract Generation Fixes

## Problem
7 broken/missing features in the Proposal Engine:

1. **No GTB branding on pages** — `gtb-logo.jpg` doesn't exist in frontend/public. Proposal HTML references it but it 404s.
2. **Quick bid is missing** — No UI or flow for quick bid generation.
3. **Preview not editable** — `dangerouslySetInnerHTML` renders read-only HTML. Can't edit before download.
4. **No team selection/hierarchy/POC per bid** — Team tab lists everyone but no assignment to a project.
5. **Templates can't be changed** — No edit UI for template content, title, or ordering.
6. **Contract blank / missing info** — `handle_proposals_generate` returns only metadata (no actual proposal content). The client-side `buildProposalHTML()` doesn't get the data it needs.
7. **No edit-before-download** — Generated proposal can't be modified before PDF/HTML download.

## Fixes

### Backend: factory_server.py
1. Fix `handle_proposals_generate` to return full proposal data (project details, team, budget breakdown, schedule) in the JSON response — not just metadata.
2. Add `POST /api/proposals/templates/update` — update template title, content, reorder.
3. Add `POST /api/proposals/team/assign` — assign team members to a project as POC.
4. Add `POST /api/proposals/quick-bid` — quick bid generation endpoint.

### Frontend: ProposalEngine.tsx
1. Fix GTB logo — create placeholder SVG logo, embed as base64 in proposal HTML so it always renders.
2. Add Quick Bid button + flow (simplified 3-section proposal).
3. Add editable preview — use `contentEditable` div so user can edit text before download.
4. Add team selection modal per project — hierarchy tree, POC assignment.
5. Add template editor — inline edit title, reorder with drag, enable/disable.
6. Wire contract generation to populate actual data from backend response.
7. Edit-before-download: editable preview with Save Draft and Download buttons.

### Data: proposal-data.json
Add `team_assignments` key mapping project_id -> [{ member_id, role_on_project, is_poc }]