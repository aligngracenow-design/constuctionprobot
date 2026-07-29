# ProBot Architect — Future Product Spec

> **Status:** Future product — separate codebase, separate server, separate pricing.
> Saved 2026-07-29. Not for current sprint.

## The Idea
AI-powered architectural drawing analyzer. Upload any plan — IFC, DXF, DWG, PDF, or image — get sub-centimeter analysis of spec conflicts, code violations, dimensional errors, material mismatches, and constructability issues.

## Why It's Separate
- Different users (architects vs GCs)
- Different data (drawings vs schedules)
- Different infrastructure (Python CAD parsing vs JSON storage)
- Separate Node server on :8770
- Separate pricing ($197-$997/mo)
- Targets architecture firms, not GCs

## The Problem It Solves
Every construction project loses 8-15% of budget to errors caught too late:
- Wall at 92mm when code requires 100mm — $12K rework
- Spec calls Type X drywall, plan shows standard — $45K
- HVAC duct through structural beam — $28K
- Door swing blocks egress by 15cm — $8K + occupancy delay

## Tech Stack
| Layer | Tool | Purpose |
|-------|------|---------|
| CAD Parsing | IfcOpenShell | IFC BIM files, 0.1mm precision |
| DXF | ezdxf | 2D plan imports, layers, dimensions |
| DWG | ODA Teigha (commercial) or LibreDWG | AutoCAD native format |
| Geometry | Shapely | 2D clash detection, clearance checking |
| OCR | PaddleOCR | Text from plan images, technical drawing optimized |
| Symbol Detection | YOLO (ultralytics) | Doors, windows, stairs, fixtures |
| AI Vision | GPT-4V via OpenRouter | Multi-modal plan reading |
| Code DB | UpCodes API | IBC/IRC/ADA searchable code database |
| Backend | Node.js + Express (:8770) | File uploads, API, SQLite |
| Frontend | Single-file HTML SPA | Zero-dependency dashboard |

## Analysis Pipeline
1. Upload: .ifc, .dxf, .dwg, .pdf, .png, .jpg — multi-sheet
2. Parse: Extract every element with geometry, materials, properties
3. OCR: Read dimensions, annotations, spec callouts
4. AI Analyze: GPT-4V reads plan like senior architect
5. Report: Prioritized issues with code refs, cost impact, fix recommendations

## 5 Issue Categories
- **Critical** — Code violations (door widths, corridor widths, fire ratings, ADA)
- **High** — Spec conflicts (wall type mismatches, material substitutions)
- **High** — Dimensional errors (string dimensions, grid offsets, height mismatches)
- **Medium** — Clash detection (duct through beam, pipe vs conduit, door swing)
- **Medium** — Constructability (beam too long for transport, pour sequence, access)

## Database Schema
- projects: id, name, job_address, project_type
- plans: id, project_id, filename, format, file_path, page_count
- elements: id, plan_id, type, dimensions, position, material, properties
- issues: id, project_id, plan_id, severity, category, description, code_ref, recommendation, cost_impact
- code_rules: id, rule_id, category, description, value, unit, applies_to, code_ref, jurisdiction
- analyses: id, project_id, started_at, completed_at, issues_found, risk_score

## Pricing
| Tier | Price | Analyses/mo | Features |
|------|-------|-------------|----------|
| Basic | $197/mo | 5 | IFC+DXF, basic code rules, dimensional check, PDF report |
| Pro | $497/mo | 20 | All formats, GPT-4V vision, spec cross-ref, clash detection |
| Enterprise | $997/mo | Unlimited | Multi-user, version diff, custom rules, API access |

## Year 1 Revenue Projection (100 customers)
- 60 Basic: $141,840
- 30 Pro: $178,920
- 10 Enterprise: $119,640
- **Total: $440,400/yr**

## Competitive Advantage
- Format-agnostic (any CAD, PDF, image)
- AI vision understands drawings like a human
- 70% less than Autodesk BIM 360 / Navisworks / Solibri
- Code checking integrated into plan analysis (not just a database)
- Automated RFI generation

## Development Roadmap (Realistic)
| Phase | Timeline | Deliverable |
|-------|----------|-------------|
| Phase 0 | Month 1 | IFC/DXF parsers, basic element extraction, SQLite schema |
| Phase 1 | Month 2 | Code rule engine (start with 50 rules, not 200), OCR integration |
| Phase 2 | Month 3 | AI vision analysis, spec checker, basic clash detector |
| Phase 3 — MVP | Month 4 | End-to-end pipeline, dashboard, deploy |
| Phase 4 | Month 5+ | DWG support, multi-page PDF, version comparison |
| Phase 5 | Month 6+ | Multi-user, API, custom rules, localization |

## Honest Dependencies
- IfcOpenShell: compiles C++ from source, 20-min build
- DWG: ODA Teigha = commercial license ($thousands/yr)
- PaddleOCR: 1.5GB, needs CUDA, fails on CPU-only
- YOLO symbol detection: needs labeled training data (thousands of annotated drawings)
- UpCodes API: paid, unknown commercial pricing
- GPT-4V: expensive ($0.01+/image, 20-sheet set = $2+/analysis)

## What We're Building INSTEAD (Now)
**ProBot Plan Reader** — PDF → AI text extraction → quantities → budget → proposal.
Uses existing PyMuPDF + gpt-4o-mini + Proposal Engine. No new dependencies.
See spec 012.

## Project Structure (When Built)
```
/opt/data/gtb-architect/
├── server.js
├── dashboard.html
├── probot-architect.db
├── analyzer/
│   ├── pipeline.py
│   ├── cad_parser.py
│   ├── dxf_parser.py
│   ├── vision.py
│   ├── code_checker.py
│   ├── spec_checker.py
│   ├── clash_detector.py
│   ├── ai_analyzer.py
│   └── reporter.py
├── rules/
│   ├── ibc_2024.json
│   ├── irc_2024.json
│   ├── ada_2010.json
│   └── local/
├── uploads/
├── reports/
└── specs/
```