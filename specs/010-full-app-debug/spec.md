# Spec 010 — ProBot Full App Debug & Bulletproofing

## Problem
App has 9 known issues ranging from crashes to missing features. Need full audit and fix.

## Priority Fixes

### P0 — CRASHES (page blanking)
1. **Extract buildProposalHTML to separate file** — Inline 130-line HTML generator in ProposalEngine.tsx causes React tree crash on any syntax error. Move to `frontend/src/lib/proposal-render.ts`.
2. **Fix cover page stub** — Case 1 returns "See title page." instead of actual cover content. Move cover rendering into the per-page function.

### P1 — BROKEN FEATURES
3. **Download uses wrong preset** — `handlePrintPDF`/`handleDownload` use `preset` state (always "full") instead of actual generation preset.
4. **AI Data Chat** — Brain chat doesn't know about live data (proposals, bids, subs). Inject data files into context.
5. **Data persistence** — Template edits and team assignments are local-only. Wire to API endpoints.

### P2 — POLISH
6. **Cover page branding** — GTB logo is a generic SVG. Use real GTB branding with proper green color scheme throughout all 22 pages.
7. **Mobile responsive** — Audit all pages for mobile breakpoints.
8. **Cleanup** — Remove orphaned files (proposal-render.js, proposal-app.js, old HTML files).

## Architecture

### File Changes
- **NEW**: `frontend/src/lib/proposal-render.ts` — extracted `buildProposalHTML` + `GTB_LOGO_SVG` + all template case content
- **MODIFY**: `frontend/src/pages/ProposalEngine.tsx` — import from proposal-render, fix download preset
- **MODIFY**: `factory_server.py` — add `get_data_context()` to `handle_brain_chat`
- **MODIFY**: `frontend/src/App.tsx` — add responsive meta viewport
- **DELETE**: `proposal-render.js`, `proposal-app.js`, `proposal-engine-live.html`, old HTML stubs

## Success Criteria
- [ ] Generate Proposal shows preview without white screen
- [ ] Quick Bid generates 3-page condensed proposal
- [ ] Brain Chat answers questions about proposals, bids, subs using live data
- [ ] Download PDF uses the correct preset (full vs quick)
- [ ] All pages render properly on mobile (320px+)
- [ ] API responses under 200ms
- [ ] Zero orphaned files in repo root