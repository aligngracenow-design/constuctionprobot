# Green Touch Builders — Proposal Engine Constitution
<!-- Sync Impact: v1.0.0 initial ratification -->

## Core Principles

### I. Single-File Deployable
Every feature MUST ship as part of a single HTML/CSS/JS bundle that can render in any browser without build tools. No npm, no webpack, no bundler required. The engine must work from a static file server or directly from disk.

### II. Editable In-Place
All data (team bios, project pipelines, templates, proposals, experience) MUST be editable directly in the browser by authorized users. No external editor, no database console, no file-upload-and-replace workflow. Edit → Save → Persist.

### III. Brand Consistency
The Green Touch Builders brand identity (logo, fonts, colors, tone) MUST be consistently applied across all generated documents — cover pages, proposals, PDFs, and the engine UI itself. The uploaded letterhead photo serves as the canonical brand mark.

### IV. Proposal as Product
Every generated proposal MUST be a complete, client-ready document with 21 templated pages covering cover, team, approach, budget, legal, and forms. The engine assembles matching experience and team assignments automatically.

### V. Keep What Works
Existing infrastructure (factory_server.py, API endpoints, upload pipeline) MUST be reused, not rebuilt. New features extend existing APIs rather than creating new services.

## Security Requirements

- API keys remain server-side only; never exposed in client JS
- Uploaded files validated by extension and size before saving
- Edit/save operations authenticated (reuse existing login system)

## Development Workflow

- All changes spec'd first via `specify` before implementation
- Ponytail ladder applied to every code change: reuse > stdlib > platform > dep > one-line > minimum
- Graphify run after significant structural changes to keep knowledge graph current

## Governance

This constitution governs all proposal engine development. Amendments require: spec update, implementation plan, and verification that all 20 foundational fixes remain intact.

**Version**: 1.0.0 | **Ratified**: 2026-07-21 | **Last Amended**: 2026-07-21
