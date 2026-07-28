# Tasks: Proposal Engine Overhaul

**Input**: [spec.md](./spec.md), [plan.md](./plan.md)

## Phase 1: Baseline Verification

- [ ] T001 Verify all 20 fixes pass automated check (grep/file scan)
- [ ] T002 [P] Verify server healthy (curl /api/health → online, factory_ready)
- [ ] T003 [P] Verify proposal-data API returns saved data (curl /api/proposal-data → source: saved)

---

## Phase 2: User Story 1 — Build & Send Proposal (P1) 🎯

**Goal**: Generate a complete proposal with correct letterhead and bios.

**Independent Test**: Open proposal-engine.html → + New Proposal → Generate → View Full Document → Cover shows photo, org chart shows correct names, all 21 pages render.

- [ ] T004 [US1] Verify header logo renders uploaded photo in browser
- [ ] T005 [US1] Generate proposal and verify cover page letterhead photo loads
- [ ] T006 [US1] Verify org chart names: Kavros (not Cavros), Ryan Williams Tech Dir, Paul Morris Partner
- [ ] T007 [US1] Verify all 21 template pages exist in generated document
- [ ] T008 [US1] Verify PDF download button functional

---

## Phase 3: User Story 2 — Edit Any Data In-Place (P1) 🎯

**Goal**: Edit, save, reload — data persists across page loads and server restarts.

**Independent Test**: Edit Ryan's bio on Team tab → Save → Reload page → Bio shows edit.

- [ ] T009 [US2] Enter edit mode on Team tab, verify all 9 members editable
- [ ] T010 [US2] Edit a field, click Save, verify data persists in proposal-data.json
- [ ] T011 [US2] Reload page, verify saved data loads (not defaults)
- [ ] T012 [US2] Enter edit mode on Templates tab, verify add/remove/toggle required
- [ ] T013 [US2] Edit Projects, Proposals, Experience tabs and verify save

---

## Phase 4: User Story 3 — Upload Brand Assets (P2)

**Goal**: Upload new files from Dashboard drop zone, see them in proposals.

**Independent Test**: Upload a test file → Verify appears in gallery → Served at /uploads/<filename>.

- [ ] T014 [US3] Verify upload drop zone visible on Dashboard
- [ ] T015 [US3] Verify existing uploaded file (IMG_3096.jpg) shows in gallery
- [ ] T016 [US3] Verify upload endpoint functional (curl POST /api/upload)
- [ ] T017 [US3] Verify uploaded file served (curl /uploads/IMG_3096.jpg → 200)

---

## Phase 5: Cross-Cutting & Polish

- [ ] T018 Rebuild graphify knowledge graph after all changes
- [ ] T019 Run full 20-point checklist one final time
- [ ] T020 Verify all pages accessible through tunnel URL
