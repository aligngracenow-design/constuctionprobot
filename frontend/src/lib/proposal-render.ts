// ── Constants ──

const CSI = [
  { code: "01", name: "General Requirements", pct: 0.09 },
  { code: "03", name: "Concrete", pct: 0.11 },
  { code: "04", name: "Masonry", pct: 0.05 },
  { code: "05", name: "Metals", pct: 0.07 },
  { code: "06", name: "Wood, Plastics & Composites", pct: 0.04 },
  { code: "07", name: "Thermal & Moisture Protection", pct: 0.06 },
  { code: "08", name: "Openings (Doors/Windows/Glass)", pct: 0.08 },
  { code: "09", name: "Finishes", pct: 0.14 },
  { code: "21", name: "Fire Suppression", pct: 0.03 },
  { code: "22", name: "Plumbing", pct: 0.07 },
  { code: "23", name: "Heating, Ventilating & AC", pct: 0.11 },
  { code: "26", name: "Electrical", pct: 0.09 },
  { code: "27", name: "Communications", pct: 0.03 },
  { code: "28", name: "Electronic Safety & Security", pct: 0.03 },
];

const PHASES = [
  { name: "Pre-Construction & Mobilization", wks: 4 },
  { name: "Demolition & Site Preparation", wks: 3 },
  { name: "Foundations & Structural", wks: 6 },
  { name: "Building Envelope / Shell", wks: 8 },
  { name: "MEP Rough-In", wks: 10 },
  { name: "Interior Finishes", wks: 8 },
  { name: "Commissioning & Closeout", wks: 4 },
];

const COMPANY = {
  name: "Green Touch Builders",
  license: "Class A Contractor — VA, DC, MD",
  phone: "703.996.9178",
  website: "greentouchbuilders.com",
  services: [
    "General Contracting",
    "Pre-Construction",
    "Design-Build",
    "Construction Management",
    "Occupied Renovations",
    "Repair & Facility Maintenance",
    "Emergency Response",
  ],
  clients: [
    "Wells Fargo",
    "EDENS",
    "Troon Golf",
    "VIDA Fitness",
    "Lauer Commercial",
    "National Theatre",
    "District Winery",
    "Peterson Companies",
    "UA Companies",
  ],
  sectors: [
    "Commercial Office",
    "Financial",
    "Hospitality",
    "Fitness",
    "Restaurant/Brewery",
    "Mixed-Use/Retail",
    "Cultural/Historic",
    "Industrial/Flex",
  ],
};

const EXP = [
  { name: "Wells Fargo DC", client: "Wells Fargo", value: "$2.3M", type: "Occupied Reno", year: "2023" },
  { name: "VIDA Fitness + Bang Salon + Aura Spa", client: "UA Companies", value: "$4.1M", type: "Ground-Up", year: "2024" },
  { name: "Capitol City Brewing", client: "Capitol City Brewing Co", value: "$3.5M", type: "Tenant Impr", year: "2024" },
  { name: "Troon Golf Corporate HQ", client: "Troon Golf", value: "$1.2M", type: "Occupied Reno", year: "2023" },
  { name: "EDENS Mixed-Use Portfolio", client: "EDENS", value: "$4.2M", type: "Tenant Impr", year: "2020-24" },
  { name: "Lauer Commercial Portfolio", client: "Lauer CRE", value: "$3.1M", type: "Tenant Impr", year: "2019-24" },
];

// ── Helpers ──

const money = (n: number) => `$${n.toFixed(1)}M`;

const initials = (name: string) =>
  name
    .split(" ")
    .map((x) => x[0])
    .join("");

// ── GTB Logo SVG ──

const GTB_LOGO_SVG =
  "data:image/svg+xml," +
  encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 84 84" width="84" height="84">' +
      '<defs><linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">' +
      '<stop offset="0%" stop-color="#084e26"/><stop offset="100%" stop-color="#0a5c30"/>' +
      "</linearGradient></defs>" +
      '<rect width="84" height="84" rx="12" fill="url(#bg)"/>' +
      '<rect x="17" y="40" width="16" height="32" fill="#fff" opacity="0.95" rx="2"/>' +
      '<rect x="37" y="22" width="16" height="50" fill="#fff" opacity="0.95" rx="2"/>' +
      '<rect x="57" y="34" width="14" height="38" fill="#fff" opacity="0.95" rx="2"/>' +
      '<rect x="21" y="45" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="28" y="45" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="21" y="54" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="28" y="54" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="41" y="27" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="48" y="27" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="41" y="35" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="48" y="35" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="41" y="43" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="48" y="43" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="41" y="51" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="48" y="51" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="60" y="39" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="67" y="39" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="60" y="47" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<rect x="67" y="47" width="4" height="4" fill="#0a5c30" rx="0.5"/>' +
      '<text x="42" y="76" text-anchor="middle" font-family="Arial Black,Impact,sans-serif" font-weight="900" font-size="11" fill="#fff" opacity="0.5" letter-spacing="0.5">GTB</text>' +
      "</svg>",
  );

// ── Build Proposal HTML ──

export function buildProposalHTML(params: {
  selectedProject: string;
  projects: any[];
  templates: any[];
  team: any[];
  projectTeamAssign: Record<string, { memberIds: string[]; pocId: string | null }>;
  templatesOrder: string[];
  overrideGenerated?: any;
  overridePreset?: string;
}): string {
  const { selectedProject, projects, templates, team, projectTeamAssign, templatesOrder, overrideGenerated, overridePreset } = params;

  const proj = projects.find((p) => p.id === selectedProject) || { name: "Proposal", client: "Client", type: "New Build", budget: 1, sqft: 1000 };
  const gen = overrideGenerated ?? {};
  const pset = overridePreset ?? gen?.preset ?? "full";
  const full = pset !== "quick";

  // For quick bid: only Cover, Budget, Signature (n=1, n=15, n=21)
  const quickPages = [1, 15, 21];
  let pages: any[];
  if (!full) {
    pages = templates.filter((t) => quickPages.includes(t.n) || t.req);
  } else {
    pages = templates.filter((t) => !t.disabled);
  }

  const no = gen?.id || `GTB-2026-0${Math.floor(Math.random() * 40) + 53}`;
  const gc = +(proj.budget * 0.09).toFixed(2);
  const total = +(proj.budget + gc).toFixed(2);
  const today = new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
  const totalWeeks = PHASES.reduce((a, ph) => a + ph.wks, 0);

  // Use assigned team if available, else all team members
  const assign = projectTeamAssign[selectedProject];
  const tm = assign?.memberIds?.length ? team.filter((m) => assign.memberIds.includes(m.name)) : team;

  const pocMember = assign?.pocId ? team.find((m) => m.name === assign.pocId) : null;
  const pocInitials = pocMember ? initials(pocMember.name) : "GT";
  const pocName = pocMember?.name || "Graham Morris";

  const logoHtml = `<img src="${GTB_LOGO_SVG}" alt="Green Touch Builders" style="width:84px;height:84px;border-radius:12px;object-fit:cover;border:2px solid #fff;box-shadow:0 4px 16px rgba(0,0,0,.25)">`;

  const letterhead = `<div style="display:flex;align-items:center;gap:16px;margin-bottom:18px">${logoHtml}<div><div style="font-weight:800;font-size:16px;color:#fff">Green Touch Builders</div><div style="font-size:11px;opacity:.85">Class A Contractor · VA · DC · MD · 25+ Years</div></div></div>`;

  const coverLogoHtml = `<img src="${GTB_LOGO_SVG}" alt="Green Touch Builders" style="max-height:60px;width:auto;display:block;margin-bottom:20px">`;

  function pageHTML(t: any): string {
    switch (t.n) {
      // ── Page 1: Cover Page ──
      case 1:
        return `<section class="pd-cover">
  ${coverLogoHtml}
  <div class="pd-cover-kicker">${pset === "quick" ? "QUICK BID" : "CONSTRUCTION PROPOSAL"}</div>
  <h1 class="pd-cover-title">${proj.name}</h1>
  <div class="pd-cover-sub">Prepared exclusively for <b>${proj.client}</b></div>
  <div class="pd-cover-meta">
    <div><span>Proposal No.</span><b>${no}</b></div>
    <div><span>Date</span><b>${today}</b></div>
    <div><span>Project Value</span><b>${money(total)}</b></div>
    <div><span>Delivery</span><b>${proj.type}</b></div>
  </div>
  <div class="pd-cover-foot">${COMPANY.name} · ${COMPANY.license} · ${COMPANY.phone} · ${COMPANY.website}</div>
</section>`;

      // ── Page 2: Our Team ──
      case 2:
        return `<section class="pd-page"><h2 class="pd-h">Our Team</h2>
<p style="font-size:13px;color:#333;margin-bottom:16px">At Green Touch Builders, our people are our most valuable asset. Every team member brings deep construction expertise, hands-on field experience, and a commitment to delivering projects that exceed expectations. From pre-construction through closeout, our team works as a single, integrated unit — with ownership personally involved at every stage.</p>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">${tm.map((m) => `<div style="text-align:center"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;margin:0 auto 6px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#444">${m.role}</div><div style="font-size:10px;color:#0a5c30;margin-top:2px">${m.yrs || ""} yrs</div></div>`).join("")}</div>
<p style="font-size:11px;color:#555;margin-top:14px;font-style:italic">Average team tenure: 15+ years in commercial construction. Class A licensed in VA, DC, and MD. OSHA 30-Hour certified across the organization.</p></section>`;

      // ── Page 3: Table of Contents ──
      case 3:
        return `<section class="pd-page"><h2 class="pd-h">Table of Contents</h2>
<p style="font-size:12px;color:#444;margin-bottom:12px">This proposal is organized into ${pages.length} sections covering every aspect of project delivery — from team qualifications and project understanding to budget, schedule, and legal terms.</p>
<ol style="margin:4px 0 4px 20px;font-size:13px;column-count:2;column-gap:40px">${pages.map((x, i) => `<li style="margin:6px 0;padding-right:8px"><span style="color:#0a5c30;font-weight:700">${i + 1}.</span> ${x.page}</li>`).join("")}</ol>
<p style="font-size:11px;color:#555;margin-top:18px;font-style:italic">All sections marked <span style="color:#0a5c30;font-weight:600">required</span> are included in both Full Proposal and Quick Bid formats.</p></section>`;

      // ── Page 4: Cover Letter ──
      case 4:
        return `<section class="pd-page"><h2 class="pd-h">Cover Letter</h2>${letterhead}<p style="margin-top:12px">${today}</p>
<p style="margin-top:10px"><b>${proj.client}</b><br>Attn: Project Leadership</p>
<p style="margin-top:12px">Dear ${proj.client} Team,</p>
<p style="margin-top:10px;line-height:1.8">Thank you for the opportunity to present this proposal for <b>${proj.name}</b>. Green Touch Builders is a Class A general contractor serving Virginia, Washington DC, and Maryland, with deep experience in ${(proj.type || "construction").toLowerCase()} delivery across the commercial, financial, hospitality, and cultural sectors.</p>
<p style="line-height:1.8">We have assembled a dedicated team led by our ownership and pre-construction leadership, and we have structured this proposal to give you a clear, transparent view of scope, cost, schedule, and the risk controls that protect your investment. Our approach is rooted in what we call <b>"earned trust"</b> — every commitment in this document is backed by a track record of delivering for repeat clients including Wells Fargo, EDENS, Troon Golf, and VIDA Fitness.</p>
<p style="line-height:1.8">Green Touch Builders is uniquely positioned to deliver this project. Our pre-construction process identifies cost-saving opportunities before construction begins. Our field teams specialize in occupied and phased environments where minimizing business disruption is paramount. And our commitment to transparency — real-time dashboards, weekly written minutes, owner-accessible documentation — means you'll never wonder where your project stands.</p>
<p style="line-height:1.8">We would welcome the opportunity to walk your team through this proposal in person and discuss how Green Touch Builders can make ${proj.name} a success.</p>
<p style="margin-top:16px">Respectfully,<br><b>${pocName}</b><br>${pocMember?.role || "President & Owner"}, Green Touch Builders</p></section>`;

      // ── Page 5: Company Overview ──
      case 5:
        return `<section class="pd-page"><h2 class="pd-h">Company Overview</h2>
<p style="line-height:1.8">${COMPANY.name} is a Class A general contractor (${COMPANY.license}) delivering complex commercial construction across the DMV. Since our founding, we have completed over 1,000 projects with a philosophy rooted in three commitments: <b>transparent pricing</b>, <b>proactive risk management</b>, and <b>hands-on ownership involvement</b> on every engagement.</p>
<p style="line-height:1.8">We specialize in ${COMPANY.services.join(", ").toLowerCase()}, with particular strength in occupied and phased environments where business continuity is non-negotiable. Our team is fluent across the full spectrum of commercial construction — from ground-up office and retail to complex renovations in active financial institutions, fitness centers, and cultural landmarks.</p>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Core Differentiators</p>
<ul style="line-height:1.9">
  <li><b>Ownership Engagement:</b> ${pocName} personally oversees every proposal and pre-construction engagement. Clients get direct access to decision-makers — not layers of corporate hierarchy.</li>
  <li><b>Value Engineering Discipline:</b> Our pre-construction process averages 12% in documented client savings through systematic scope validation and subcontractor market testing.</li>
  <li><b>Real-Time Transparency:</b> Every Green Touch project includes an owner dashboard with daily photos, schedule updates, budget tracking, and document access — available 24/7.</li>
  <li><b>Occupied Expertise:</b> Specialized protocols for working in active environments — dust containment, noise management, after-hours work — developed through hundreds of occupied renovation projects.</li>
  <li><b>Self-Performance Capability:</b> We self-perform select trades including carpentry, demolition, doors/hardware, and general conditions, giving us greater control over schedule and quality.</li>
</ul>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Approved Vendor Status</p>
<p style="line-height:1.8">Green Touch Builders is an approved vendor for CBRE and Peterson Companies, reflecting our standing as a trusted partner in the institutional commercial real estate market.</p>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Founded: 2011 · Projects Completed: 1,000+ · Repeat Client Rate: > 80% · EMR: < 0.85</p></section>`;

      // ── Page 6: Organizational Chart ──
      case 6:
        return `<section class="pd-page"><h2 class="pd-h">Organizational Chart</h2>
<p style="font-size:12px;color:#333;margin-bottom:16px">Green Touch Builders' flat organizational structure puts ownership and senior leadership directly in the project workflow. There are no layers between the decision-makers and the project team — every team member has direct access to the President and can escalate issues instantly.</p>
<div style="display:flex;flex-direction:column;gap:10px;align-items:center">
  <div style="background:#0a5c30;color:#fff;padding:10px 18px;border-radius:8px;font-weight:600;font-size:14px;text-align:center">${pocName}<br><span style="font-size:11px;opacity:0.85">${pocMember?.role || "President / Owner"}</span></div>
  <div style="width:2px;height:16px;background:#0a5c30;opacity:0.3"></div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">
    ${tm.filter((m) => ["Chief Estimator", "Director of Pre-Construction", "General Superintendent"].includes(m.role)).map((m) => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px;text-align:center">${m.name}<br><span style="font-size:10px;opacity:0.75">${m.role}</span></div>`).join("")}
  </div>
  <div style="width:2px;height:12px;background:#0a5c30;opacity:0.2"></div>
  <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">
    ${tm.filter((m) => !["Chief Estimator", "Director of Pre-Construction", "General Superintendent", "President / Owner"].includes(m.role)).map((m) => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px;text-align:center">${m.name}<br><span style="font-size:10px;opacity:0.75">${m.role}</span></div>`).join("") || '<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">Project Team</div>'}
  </div>
</div>
<p style="font-size:11px;color:#555;margin-top:18px;font-style:italic">For this project, ${pocName} serves as Executive Sponsor with full authority. Daily operations are led by the Project Manager with direct reporting to ownership. All subcontractor and field coordination flows through the Superintendent.</p></section>`;

      // ── Page 7: Low-Risk Delivery Approach ──
      case 7:
        return `<section class="pd-page"><h2 class="pd-h">Low-Risk Delivery Approach</h2>
<p style="line-height:1.8;margin-bottom:12px">Construction risk is not managed during construction — it is eliminated during pre-construction. We earn the lowest-risk path to completion through disciplined pre-construction that starts the moment we receive your documents. Before a single dollar is committed to the field, our team has already identified conflicts, validated pricing, and planned every phase.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0">
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:4px">🔍 Constructability Review</div>
    <p style="font-size:11px;color:#333;line-height:1.6">Identify conflicts between disciplines and optimize building systems during design, where changes cost pennies — not in the field, where they cost thousands.</p>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:4px">💰 Value Engineering</div>
    <p style="font-size:11px;color:#333;line-height:1.6">Validate every line item against current subcontractor market pricing. Our CPE-certified Chief Estimator maintains a live cost database updated quarterly with DMV-specific rates.</p>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:4px">📋 Logistics & Phasing</div>
    <p style="font-size:11px;color:#333;line-height:1.6">Protect occupied operations with detailed phasing plans that maintain egress, access, HVAC, and quiet zones during business hours.</p>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:4px">🛡️ Contingency Discipline</div>
    <p style="font-size:11px;color:#333;line-height:1.6">A transparent, disclosed owner contingency — not padded line items buried in dozens of divisions. You always know how much buffer remains.</p>
  </div>
</div>
<p style="line-height:1.8">During delivery, daily field reporting and a real-time owner dashboard mean issues surface in hours, not at month-end. Our safety program, led by a Master Electrician General Superintendent with OSHA 500 Trainer certification, targets zero recordables on every project.</p>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Average EMR: below 0.85 · Zero lost-time incidents on repeat client projects since 2019 · 100% subcontractor pre-qualification rate</p></section>`;

      // ── Page 8: Technical Competence ──
      case 8:
        return `<section class="pd-page"><h2 class="pd-h">Technical Competence</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders is fluent across the full CSI MasterFormat spectrum. Our pre-construction and field leadership hold Class A contractor licenses in Virginia, DC, and Maryland, with certifications including Certified Professional Estimator (CPE), OSHA 30-Hour, OSHA 500 Trainer, and Master Electrician. We coordinate architects, engineers, and specialty consultants through a single accountable point of contact — eliminating the finger-pointing that plagues multi-party projects.</p>
<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:16px">${CSI.map((d) => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:4px 10px;border-radius:10px"><b>${d.code}</b> · ${d.name}</span>`).join("")}</div>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">BIM & Technology Platform</p>
<ul style="line-height:1.8">
  <li>Bluebeam Studio for real-time document markup and RFI tracking across all project stakeholders.</li>
  <li>Procore / Autodesk Build for centralized document control, submittal workflow, and field management.</li>
  <li>MS Project / Primavera P6 for CPM scheduling with resource-leveled critical path analysis.</li>
  <li>Custom owner dashboard with daily photo logs, budget burn-down charts, and milestone tracking.</li>
</ul>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Self-performed trades: Carpentry, Demolition, Doors & Hardware, General Conditions, Site Protection, Final Cleaning</p></section>`;

      // ── Page 9: Pre-Construction Approach ──
      case 9:
        return `<section class="pd-page"><h2 class="pd-h">Pre-Construction Approach</h2>
<p style="line-height:1.8;margin-bottom:14px">Our pre-construction process is structured, transparent, and owner-inclusive. We don't guess — we validate. Every budget number reflects real subcontractor quotes or historical cost data from comparable projects in the DMV. The result: a construction-ready budget, not a conceptual estimate.</p>
<ol style="margin:6px 0 6px 20px;line-height:2">
  <li><b>Discovery & Program Validation</b> — Understand project goals, success criteria, budget targets, and schedule drivers. Identify key stakeholders and decision-making protocols. Review all existing drawings, specifications, and site information.</li>
  <li><b>Constructability & Systems Review</b> — Conduct a detailed document review to identify conflicts between architectural, structural, and MEP systems. Flag coordination issues and long-lead items before they become schedule risks. Issue formal constructability report within 10 business days.</li>
  <li><b>Estimating & Subcontractor Outreach</b> — Develop a CSI MasterFormat budget based on market-true subcontractor pricing. Solicit competitive bids from our pre-qualified trade partner network. Validate quantities through on-screen takeoff.</li>
  <li><b>Value Engineering Workshop</b> — Present cost-saving alternatives with clear trade-offs. Document every VE recommendation — what changes, what doesn't, and the net savings. Owner decides which options to adopt; nothing changes without approval.</li>
  <li><b>Scheduling & Logistics Planning</b> — Build a resource-loaded CPM schedule identifying the critical path. Develop the site logistics plan covering access, staging, hoisting, and phasing. Coordinate with owner on business continuity requirements for occupied spaces.</li>
  <li><b>Procurement Strategy</b> — Identify all long-lead items with procurement timelines. Issue Letters of Intent for critical path materials as soon as the budget is approved. Establish subcontractor buy-out schedule and target dates.</li>
  <li><b>Proposal & Mobilization</b> — Deliver a transparent, line-item proposal with documented assumptions and exclusions. Upon acceptance, execute a structured handoff from pre-construction to the field team within 2 weeks.</li>
</ol></section>`;

      // ── Page 10: Team Bios ──
      case 10:
        return `<section class="pd-page"><h2 class="pd-h">Team Bios</h2>
<p style="font-size:12px;color:#333;margin-bottom:14px">The Green Touch Builders team brings an average of 15+ years of commercial construction experience across office, retail, hospitality, fitness, and cultural projects. Every member is Class A licensed and OSHA 30-Hour certified. Detailed biographies follow below.</p>
${tm.map((m) => `<div style="border-top:1px solid #e0e0e0;padding:16px 0;page-break-inside:avoid">
  <div style="font-size:15px;font-weight:700;margin-bottom:2px">${m.name} <span style="font-size:12px;color:#0a5c30;font-weight:600">— ${m.role}</span> <span style="color:#0a5c30;font-size:11px;background:#eafaf0;padding:2px 7px;border-radius:8px;margin-left:4px">${m.yrs || ""} yrs</span></div>
  ${m.edu ? `<div style="font-size:11px;color:#444;margin-bottom:4px">🎓 ${m.edu}</div>` : ""}
  <p style="margin:8px 0;line-height:1.7;font-size:12px">${m.bio || "Seasoned construction professional with deep experience delivering complex commercial projects across the DMV. Known for clear communication, proactive problem-solving, and uncompromising commitment to quality and schedule."}</p>
  <div style="display:flex;flex-wrap:wrap;gap:5px;margin:8px 0">${(m.certs || []).concat(m.spec || []).map((c: string) => `<span style="font-size:10px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:2px 8px;border-radius:10px">${c}</span>`).join("")}</div>
  ${m.cap ? `<p style="font-style:italic;color:#444;margin-top:6px;font-size:12px;border-left:3px solid #0a5c30;padding-left:10px">"${m.cap}"</p>` : ""}
  ${m.projects ? `<div style="margin-top:6px;font-size:11px;color:#333"><b>Key Projects:</b> ${(Array.isArray(m.projects) ? m.projects.join(" · ") : m.projects)}</div>` : ""}
</div>`).join("")}
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Resumes and additional references available upon request. All team members undergo annual OSHA refresher training and carry current First Aid/CPR certification.</p></section>`;

      // ── Page 11: Client List ──
      case 11:
        return `<section class="pd-page"><h2 class="pd-h">Client List</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders serves a diverse portfolio of institutional, corporate, and entrepreneurial clients across the Washington DC metropolitan area. Our clients span eight distinct market sectors, and over 80% of our work comes from repeat clients and referrals — the strongest endorsement our service can earn.</p>
<div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px">${COMPANY.clients.map((c) => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:4px 10px;border-radius:10px">${c}</span>`).join("")}</div>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Sectors Served</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;font-size:12px">
  ${COMPANY.sectors.map((s) => `<div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:8px 12px">🏢 ${s}</div>`).join("")}
</div>
<p style="font-size:11px;color:#555;margin-top:14px;font-style:italic">Green Touch is an approved vendor for CBRE and Peterson Companies. Client contact information and specific project references provided upon request for short-listed proposers.</p></section>`;

      // ── Page 12: Project Experience Portfolio ──
      case 12:
        return `<section class="pd-page"><h2 class="pd-h">Project Experience Portfolio</h2>
<p style="line-height:1.8;margin-bottom:14px">Our portfolio demonstrates consistent delivery across project types, sizes, and sectors. Every project listed below was delivered on time and on budget — many under budget through our value engineering process. The following are representative projects that align with the scope and complexity of ${proj.name}.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">${EXP.map((e) => `<div style="border:1px solid #ddd;border-radius:8px;padding:12px;background:#fff">
  <div style="font-weight:700;font-size:13px">${e.name}</div>
  <div style="color:#0a5c30;font-size:12px;font-weight:600">${e.client}</div>
  <div style="display:flex;justify-content:space-between;font-size:11px;color:#333;margin-top:8px">
    <span style="background:#eafaf0;color:#0a5c30;padding:1px 7px;border-radius:8px">${e.type}</span>
    <span>${e.year}</span>
    <span style="font-weight:700;color:#0a5c30">${e.value}</span>
  </div>
</div>`).join("")}</div>
<div style="margin-top:18px;padding:12px;background:#fefce8;border:1px solid #fde68a;border-radius:8px">
  <p style="font-size:13px;font-weight:700;color:#92400e;margin-bottom:4px">Additional Project Types Completed</p>
  <p style="font-size:11px;color:#333;line-height:1.7">Restaurant / Brewery Build-Outs · Design-Build Spa & Wellness Centers · Multi-Site Retail Rollouts · Ground-Up Fitness Facilities · Historic Theatre Renovation · Mixed-Use Tenant Improvements · Corporate Office Fit-Outs · Industrial Flex Space · Medical Office Interiors</p>
</div></section>`;

      // ── Page 13: References ──
      case 13:
        return `<section class="pd-page"><h2 class="pd-h">References</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders has built its reputation on repeat business and referrals. Over 80% of our annual revenue comes from clients who have worked with us before — a direct reflection of our commitment to quality, transparency, and partnership. Detailed contact information for specific project references is provided upon request for short-listed proposers.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0">
  <div style="border:1px solid #e0e0e0;border-radius:8px;padding:14px">
    <div style="font-weight:700;font-size:13px;color:#0a5c30">Financial / Corporate</div>
    <div style="font-size:12px;color:#333;line-height:1.6;margin-top:4px">Wells Fargo (DC Portfolio)<br>Lauer Commercial Real Estate<br>Peterson Companies<br>EDENS</div>
  </div>
  <div style="border:1px solid #e0e0e0;border-radius:8px;padding:14px">
    <div style="font-weight:700;font-size:13px;color:#0a5c30">Hospitality / Restaurant</div>
    <div style="font-size:12px;color:#333;line-height:1.6;margin-top:4px">District Winery<br>Capitol City Brewing Co.<br>Troon Golf<br>National Theatre</div>
  </div>
  <div style="border:1px solid #e0e0e0;border-radius:8px;padding:14px">
    <div style="font-weight:700;font-size:13px;color:#0a5c30">Fitness / Wellness</div>
    <div style="font-size:12px;color:#333;line-height:1.6;margin-top:4px">UA Companies / VIDA Fitness<br>Pure Barre (Multi-Location)<br>Barre3 · Alloy PT · Pure Sweat<br>Woodhouse Day Spa</div>
  </div>
  <div style="border:1px solid #e0e0e0;border-radius:8px;padding:14px">
    <div style="font-weight:700;font-size:13px;color:#0a5c30">Institutional / Cultural</div>
    <div style="font-size:12px;color:#333;line-height:1.6;margin-top:4px">Waldorf School Alexandria<br>Higher Ground Education<br>Sonic Drive-In (Ground-Up)</div>
  </div>
</div>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Contact names, phone numbers, and email addresses for each reference available through your Green Touch pre-construction lead upon request.</p></section>`;

      // ── Page 14: Proposal Letter ──
      case 14:
        return `<section class="pd-page"><h2 class="pd-h">Proposal Letter</h2>
<p style="line-height:1.8;margin-bottom:12px">Green Touch Builders hereby proposes to furnish all labor, materials, equipment, supervision, and coordination necessary to complete <b>${proj.name}</b> for <b>${proj.client}</b> in accordance with the contract documents, specifications, and drawings provided by the Owner and/or Owner's design team, for a total proposed price of <b>${money(total)}</b> (${proj.type} delivery method).</p>
<p style="line-height:1.8;margin-bottom:12px">This proposal is valid for <b>30 days</b> from ${today} and reflects current market conditions, subcontractor pricing, and material costs as of the proposal date. Pricing excludes owner-furnished items, building permits, impact fees, utility connection charges, and hazardous material abatement unless specifically noted elsewhere in this document.</p>
<div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:16px;margin:16px 0">
  <p style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:6px">Proposal At-a-Glance</p>
  <table style="width:100%;font-size:12px;border-collapse:collapse">
    <tr><td style="padding:4px 0;font-weight:600;width:40%">Project</td><td style="padding:4px 0">${proj.name}</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Client</td><td style="padding:4px 0">${proj.client}</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Delivery Method</td><td style="padding:4px 0">${proj.type}</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Proposed Price</td><td style="padding:4px 0;font-weight:700;color:#0a5c30">${money(total)}</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Schedule Duration</td><td style="padding:4px 0">${totalWeeks} weeks from Notice to Proceed</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Proposal Valid Until</td><td style="padding:4px 0">${new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })}</td></tr>
  </table>
</div>
<p style="line-height:1.8">We look forward to the opportunity to deliver this project with the quality, transparency, and partnership that define every Green Touch Builders engagement.</p></section>`;

      // ── Page 15: Budget / Estimate (CSI) ──
      case 15: {
        const rows = CSI.map(
          (d) =>
            `<tr><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.code}</td><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.name}</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$${(proj.budget * d.pct).toFixed(1)}M</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">${Math.round(d.pct * 100)}%</td></tr>`,
        ).join("");
        return `<section class="pd-page"><h2 class="pd-h">Budget / Estimate (CSI MasterFormat)</h2>
<p style="font-size:12px;color:#333;margin-bottom:12px">The following budget is organized by CSI MasterFormat division and reflects current market pricing from Green Touch's DMV cost database, validated against active subcontractor quotes. All figures are in millions of dollars and represent direct construction costs. General Conditions are shown as a separate line item.</p>
<table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:8px 10px;font-size:11px">Div</th><th style="text-align:left;padding:8px 10px;font-size:11px">Description</th><th style="text-align:right;padding:8px 10px;font-size:11px">Amount</th><th style="text-align:right;padding:8px 10px;font-size:11px">%</th></tr></thead><tbody>${rows}<tr style="font-weight:700;background:#f3faf5"><td style="padding:6px 10px"></td><td style="padding:6px 10px">Construction Subtotal</td><td style="text-align:right;padding:6px 10px">${money(proj.budget)}</td><td style="text-align:right;padding:6px 10px">100%</td></tr><tr><td style="padding:6px 10px;border-bottom:1px solid #eee">01</td><td style="padding:6px 10px;border-bottom:1px solid #eee">General Conditions (9%) — Supervision, Site Logistics, Temporary Facilities, Cleanup, Project Management, Safety</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">${money(gc)}</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">9%</td></tr><tr style="font-weight:800;background:#eafaf0"><td style="padding:8px 10px"></td><td style="padding:8px 10px"><b>Proposal Total</b></td><td style="text-align:right;padding:8px 10px"><b>${money(total)}</b></td><td style="padding:8px 10px"></td></tr></tbody></table>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">Estimate prepared using Green Touch Builders' proprietary cost database with current DMV market rates. Per-square-foot cost: approximately $${Math.round((total * 1000000) / (proj.sqft || 1000)).toLocaleString()}/SF. Final pricing confirmed at subcontractor buy-out. Price escalation clause applies beyond 90 days from proposal date. Owner contingency and FF&E are excluded unless specifically noted.</p></section>`;
      }

      // ── Page 16: Project Schedule ──
      case 16: {
        let wk = 0;
        const srows = PHASES.map((ph) => {
          const s = wk + 1;
          wk += ph.wks;
          return `<tr><td style="padding:6px 10px;border-bottom:1px solid #eee">${ph.name}</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">Wk ${s}–${wk}</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">${ph.wks} wks</td></tr>`;
        }).join("");
        return `<section class="pd-page"><h2 class="pd-h">Project Schedule</h2>
<p style="font-size:12px;color:#333;margin-bottom:12px">The following is a summary-level CPM schedule showing major project phases, durations, and sequencing. The total estimated duration is <b>${totalWeeks} weeks</b> from Notice to Proceed. A detailed, resource-loaded schedule with milestone dates and critical path identification will be developed during pre-construction and updated weekly during construction.</p>
<table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:8px 10px;font-size:11px">Phase</th><th style="text-align:right;padding:8px 10px;font-size:11px">Window</th><th style="text-align:right;padding:8px 10px;font-size:11px">Duration</th></tr></thead><tbody>${srows}<tr style="font-weight:800;background:#eafaf0"><td style="padding:8px 10px"><b>Total Duration</b></td><td style="padding:8px 10px"></td><td style="text-align:right;padding:8px 10px"><b>${totalWeeks} weeks</b></td></tr></tbody></table>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">Schedule assumes standard business hours (M-F, 7am–5pm), normal weather conditions, and timely owner decisions. Weather days and owner-caused delays extend completion accordingly. Weekend and overtime work available at premium rates for schedule acceleration. Long-lead procurement items are ordered during Pre-Construction to protect the critical path.</p></section>`;
      }

      // ── Page 17: General Conditions ──
      case 17:
        return `<section class="pd-page"><h2 class="pd-h">General Conditions</h2>
<p style="line-height:1.8;margin-bottom:12px">Green Touch Builders maintains rigorous general conditions standards across every project. These requirements apply to all subcontractors, vendors, and site personnel. Compliance is monitored daily by the on-site Superintendent and verified during weekly project meetings.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0">
  <div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:12px"><div style="font-weight:700;color:#0a5c30;font-size:12px;margin-bottom:4px">📅 Meetings & Communication</div><p style="font-size:11px;color:#333;line-height:1.6">Weekly OAC (Owner-Architect-Contractor) progress meetings with written minutes distributed to all stakeholders within 24 hours. Pre-installation conferences for major trades and systems.</p></div>
  <div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:12px"><div style="font-weight:700;color:#0a5c30;font-size:12px;margin-bottom:4px">📋 Submittals & RFIs</div><p style="font-size:11px;color:#333;line-height:1.6">Submittal log maintained with 2-week turnaround target. RFIs responded to within 2 business days; urgent RFIs prioritized for same-day response. All submittals tracked in Procore/Bluebeam.</p></div>
  <div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:12px"><div style="font-weight:700;color:#0a5c30;font-size:12px;margin-bottom:4px">🛡️ Subcontractor Management</div><p style="font-size:11px;color:#333;line-height:1.6">Default insurance, bonds, and licensing verified for every subcontractor prior to mobilization. 100% pre-qualification rate. Written safety program and site-specific plan required from all trade partners.</p></div>
  <div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:12px"><div style="font-weight:700;color:#0a5c30;font-size:12px;margin-bottom:4px">📸 Documentation</div><p style="font-size:11px;color:#333;line-height:1.6">Daily field reports with progress photos uploaded to the owner dashboard by 10:00 AM following day. Weather conditions, manpower counts, work performed, and any issues documented.</p></div>
  <div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:12px"><div style="font-weight:700;color:#0a5c30;font-size:12px;margin-bottom:4px">🔍 Quality Control</div><p style="font-size:11px;color:#333;line-height:1.6">Inspections at each milestone: foundation, rough-in (MEP), drywall close-up, finishes, and final punch list. Testing and commissioning coordinated with third-party agencies.</p></div>
  <div style="background:#f8faf8;border:1px solid #e8efe8;border-radius:6px;padding:12px"><div style="font-weight:700;color:#0a5c30;font-size:12px;margin-bottom:4px">🔄 Change Management</div><p style="font-size:11px;color:#333;line-height:1.6">Change orders documented, priced, and approved in writing before execution. 5-business-day turnaround on change order proposals. Emergency changes: verbal approval with written confirmation within 48 hours.</p></div>
</div>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Full General Conditions specification available in the contract documents. These standards are non-negotiable and apply to every Green Touch Builders project regardless of size or type.</p></section>`;

      // ── Page 18: Contract Summary ──
      case 18: {
        const contractRows = [
          ["Contractor", COMPANY.name],
          ["License", COMPANY.license],
          ["Project", proj.name],
          ["Client", proj.client],
          ["Delivery Method", proj.type],
          ["Proposed Price", `<b>${money(total)}</b>`],
          ["Schedule Duration", `${totalWeeks} weeks estimated from Notice to Proceed`],
          ["Payment Terms", "Monthly AIA G702/703, net 30, 10% retainage (reduced to 5% at 50% completion)"],
          ["Project Size", `${(proj.sqft || 0).toLocaleString()} SF`],
          ["Proposal No.", no],
          ["Date", today],
          ["Valid Until", new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })],
        ];
        return `<section class="pd-page"><h2 class="pd-h">Contract Summary</h2>
<p style="font-size:12px;color:#333;margin-bottom:12px">The following summarizes the key contract terms for ${proj.name}. This summary is for reference only; the binding agreement is the final construction contract executed between ${proj.client} and ${COMPANY.name}.</p>
<table style="width:100%;border-collapse:collapse;font-size:12px;margin-bottom:20px"><tbody>${contractRows
          .map(
            ([label, val]) =>
              `<tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;width:40%;background:#f9faf9">${label}</td><td style="padding:8px 10px;border-bottom:1px solid #eee">${val}</td></tr>`,
          )
          .join("")}</tbody></table>
<div style="padding:16px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;margin-bottom:14px">
  <p style="font-size:13px;font-weight:700;margin-bottom:8px;color:#0a5c30">Scope of Work</p>
  <p style="font-size:12px;color:#333;line-height:1.8">Green Touch Builders agrees to provide all labor, materials, equipment, supervision, and coordination necessary for the complete construction of <b>${proj.name}</b> for <b>${proj.client}</b>, located at the project site, in accordance with the contract documents, drawings, specifications, and all applicable codes and regulations. The Work includes but is not limited to all divisions of work as outlined in the proposal budget, general conditions, and associated scope documents, for the sum of <b>${money(total)}</b>.</p>
</div>
<div style="padding:16px;background:#fefce8;border:1px solid #fde68a;border-radius:8px">
  <p style="font-size:13px;font-weight:700;margin-bottom:8px;color:#92400e">Key Terms &amp; Conditions</p>
  <ul style="font-size:12px;color:#333;line-height:2.0;padding-left:20px">
    <li><b>Payment:</b> Monthly AIA G702/G703 applications with 10% retainage until 50% completion, then retainage reduced to 5%. Net 30 payment terms.</li>
    <li><b>Schedule of Values:</b> Submitted within 14 days of Notice to Proceed for Owner approval.</li>
    <li><b>Substantial Completion:</b> ${totalWeeks} weeks from NTP, subject to weather delays, change orders, and owner-caused delays.</li>
    <li><b>Warranty:</b> 1-year workmanship warranty from Substantial Completion. All manufacturer warranties assigned to Owner.</li>
    <li><b>Insurance:</b> $2M Commercial General Liability, $1M Automobile Liability, Workers Compensation (Statutory), $5M Umbrella/Excess. Owner named as additional insured.</li>
    <li><b>Change Orders:</b> Written approval required before execution. Time and material with prior authorization for emergency changes.</li>
    <li><b>Retainage:</b> 10% held on first 50% of work, reduced to 5% thereafter. Released upon Substantial Completion minus punch list value (150% of estimated punch list cost).</li>
    <li><b>Termination:</b> Either party may terminate with 30 days written notice. Contractor entitled to payment for work completed plus reasonable demobilization costs.</li>
    <li><b>Governing Law:</b> Commonwealth of Virginia. Venue: Fairfax County Circuit Court.</li>
    <li><b>Dispute Resolution:</b> Mediation, then binding arbitration per AAA Construction Industry Rules.</li>
  </ul>
</div></section>`;
      }

      // ── Page 19: Qualified Subcontractors ──
      case 19:
        return `<section class="pd-page"><h2 class="pd-h">Qualified Subcontractors</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders maintains a pre-qualified network of trade partners across every CSI division. Every subcontractor undergoes a rigorous vetting process that verifies licensing, insurance coverage, safety history, financial stability, and past performance on comparable projects. No subcontractor sets foot on a Green Touch job site without full qualification.</p>
<table style="width:100%;border-collapse:collapse;margin:12px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:8px 10px;font-size:11px">Trade Category</th><th style="text-align:left;padding:8px 10px;font-size:11px">CSI Division</th><th style="text-align:center;padding:8px 10px;font-size:11px">Pre-Qualified Partners</th><th style="text-align:left;padding:8px 10px;font-size:11px">Certification Required</th></tr></thead>
  <tbody>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Concrete — Cast-in-Place & Flatwork</td><td style="padding:6px 10px;border-bottom:1px solid #eee">03</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">ACI Certified</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Masonry — CMU, Brick, Stone</td><td style="padding:6px 10px;border-bottom:1px solid #eee">04</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">MCAA Certified</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Structural & Miscellaneous Steel</td><td style="padding:6px 10px;border-bottom:1px solid #eee">05</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">AISC Certified</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Carpentry — Rough & Finish</td><td style="padding:6px 10px;border-bottom:1px solid #eee">06</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">Self-Perform</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Green Touch In-House</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Roofing & Waterproofing</td><td style="padding:6px 10px;border-bottom:1px solid #eee">07</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">4+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">NRCA Member, Mfr. Certified</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Glazing / Storefront / Curtain Wall</td><td style="padding:6px 10px;border-bottom:1px solid #eee">08</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">AGC Certified, NGA Member</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Drywall, Acoustical & Finishes</td><td style="padding:6px 10px;border-bottom:1px solid #eee">09</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">4+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">AWCI Member</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Fire Suppression / Sprinkler</td><td style="padding:6px 10px;border-bottom:1px solid #eee">21</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">NICET Level III/IV</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Plumbing & Medical Gas</td><td style="padding:6px 10px;border-bottom:1px solid #eee">22</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">4+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Master Plumber License</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">HVAC / Mechanical</td><td style="padding:6px 10px;border-bottom:1px solid #eee">23</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">4+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Master HVAC License, NATE</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Electrical — Power & Lighting</td><td style="padding:6px 10px;border-bottom:1px solid #eee">26</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">4+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Master Electrician License</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Low Voltage / Communications</td><td style="padding:6px 10px;border-bottom:1px solid #eee">27</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">BICSI Certified, RCDD</td></tr>
    <tr><td style="padding:6px 10px;">Electronic Safety & Security</td><td style="padding:6px 10px;">28</td><td style="text-align:center;padding:6px 10px;color:#0a5c30;font-weight:600">3+</td><td style="padding:6px 10px;font-size:11px">NICET Fire Alarm, UL Listed</td></tr>
  </tbody>
</table>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">Subcontractors listed are pre-qualified partners available for competitive bid. Final subcontractor selection is confirmed at buy-out with owner review. All trade partners carry insurance limits equal to or exceeding Green Touch Builders' requirements. Subcontractor pre-qualification packets available for owner review upon request.</p></section>`;

      // ── Page 20: Certificate of Insurance ──
      case 20:
        return `<section class="pd-page"><h2 class="pd-h">Certificate of Insurance</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders maintains comprehensive insurance coverage that exceeds industry standards. All policies are issued by A.M. Best A-rated carriers. Certificates of Insurance naming <b>${proj.client}</b> and its designated representatives as additional insureds will be provided upon contract award. Waiver of subrogation endorsements are included where permitted by policy terms.</p>
<table style="width:100%;border-collapse:collapse;margin:12px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff">
    <th style="text-align:left;padding:8px 10px;font-size:11px">Coverage Type</th>
    <th style="text-align:right;padding:8px 10px;font-size:11px">Limit (Per Occurrence)</th>
    <th style="text-align:right;padding:8px 10px;font-size:11px">Aggregate</th>
    <th style="text-align:left;padding:8px 10px;font-size:11px">Notes</th>
  </tr></thead>
  <tbody>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Commercial General Liability</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$2,000,000</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$4,000,000</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Per Project Aggregate</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Automobile Liability</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$1,000,000</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$2,000,000</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Any Auto — Owned, Hired, Non-Owned</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Workers Compensation</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$500,000</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">Statutory</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Employers Liability: $500K/$500K/$500K</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Umbrella / Excess Liability</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$5,000,000</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$5,000,000</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Follows Form — Excess over GL, Auto, EL</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Builder's Risk</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">Project Value</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">—</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Per project; included in GCs</td></tr>
    <tr><td style="padding:6px 10px;font-weight:600">Professional Liability</td><td style="text-align:right;padding:6px 10px;">$2,000,000</td><td style="text-align:right;padding:6px 10px;">$4,000,000</td><td style="padding:6px 10px;font-size:11px">Design-Build & Consulting Services</td></tr>
  </tbody>
</table>
<div style="margin-top:16px;padding:14px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px">
  <p style="font-size:13px;font-weight:700;margin-bottom:6px;color:#0a5c30">Additional Insured & Waiver of Subrogation</p>
  <p style="font-size:12px;color:#333;line-height:1.7">${proj.client}, its officers, directors, employees, and agents will be named as <b>Additional Insureds</b> on the Commercial General Liability and Umbrella/Excess policies using ISO CG 20 10 (ongoing operations) and CG 20 37 (completed operations) endorsement forms. Waiver of Subrogation applies to Workers Compensation and General Liability policies where permitted. Certificates will be issued within 10 business days of contract execution.</p>
</div>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">All policies are placed with A.M. Best A-rated (or better) carriers. Insurance requirements for subcontractors mirror or exceed Green Touch's coverage minimums. Certificates of Insurance from all trade partners are collected and verified prior to mobilization.</p></section>`;

      // ── Page 21: Acceptance & Signature ──
      case 21:
        return `<section class="pd-page"><h2 class="pd-h">Acceptance &amp; Signature</h2>
<p style="line-height:1.8;margin-bottom:8px">By signing below, <b>${proj.client}</b> (the "Owner") accepts Proposal <b>${no}</b> submitted by <b>Green Touch Builders</b> (the "Contractor") for the total proposed price of <b>${money(total)}</b> and authorizes the Contractor to proceed with the Work as described in the contract documents, this proposal, and any attachments incorporated by reference.</p>
<p style="line-height:1.8;margin-bottom:16px">This acceptance constitutes a binding agreement subject to the terms and conditions outlined in Section 18 (Contract Summary) and Section 32 (Warranty &amp; Terms) of this proposal. Execution may be by original, facsimile, or electronic signature (e.g., DocuSign), each of which shall be deemed an original.</p>
<div style="display:flex;gap:30px;margin-top:40px;flex-wrap:wrap">
  <div style="flex:1;min-width:200px">
    <div style="border-bottom:2px solid #333;height:40px;margin-bottom:6px"></div>
    <div style="font-size:12px;font-weight:600">${proj.client} — Authorized Signature</div>
    <div style="font-size:10px;color:#555;margin-top:2px">Printed Name &amp; Title</div>
  </div>
  <div style="flex:1;min-width:200px">
    <div style="border-bottom:2px solid #333;height:40px;margin-bottom:6px"></div>
    <div style="font-size:12px;font-weight:600">Date</div>
    <div style="font-size:10px;color:#555;margin-top:2px">MM / DD / YYYY</div>
  </div>
</div>
<div style="display:flex;gap:30px;margin-top:30px;flex-wrap:wrap">
  <div style="flex:1;min-width:200px">
    <div style="border-bottom:2px solid #333;height:40px;margin-bottom:6px"></div>
    <div style="font-size:12px;font-weight:600">${COMPANY.name} — ${pocName}</div>
    <div style="font-size:10px;color:#555;margin-top:2px">${pocMember?.role || "President & Owner"}</div>
  </div>
  <div style="flex:1;min-width:200px">
    <div style="border-bottom:2px solid #333;height:40px;margin-bottom:6px"></div>
    <div style="font-size:12px;font-weight:600">Date</div>
    <div style="font-size:10px;color:#555;margin-top:2px">MM / DD / YYYY</div>
  </div>
</div>
<div style="margin-top:40px;padding:14px;background:#fefce8;border:1px solid #fde68a;border-radius:8px">
  <p style="font-size:12px;color:#92400e;font-weight:600;margin-bottom:4px">Important Notice</p>
  <p style="font-size:11px;color:#333;line-height:1.7">This proposal shall become a binding contract upon execution by both parties. The Contractor is not authorized to commence Work until a fully executed copy of this proposal and any required notices to proceed have been received. Insurance certificates and performance/payment bonds (if required) shall be furnished within 10 business days of contract execution.</p>
</div></section>`;

      // ── Page 22: Your GreenTouch Team ──
      case 22:
        return `<section class="pd-page"><h2 class="pd-h">Your GreenTouch Team</h2>
<p style="font-size:12px;color:#333;margin-bottom:16px;line-height:1.7">The following individuals are assigned to ${proj.name} and will serve as your dedicated project team. Each team member has been selected based on their specific expertise with ${(proj.type || "commercial construction").toLowerCase()} projects. Your primary point of contact is <b>${pocName}</b>${assign?.pocId ? ` (marked with <span style="color:#f59e0b">★</span>)` : ""}.</p>
<div style="display:flex;flex-wrap:wrap;gap:16px;justify-content:center">${tm
          .map(
            (m) =>
              `<div style="text-align:center;width:130px;page-break-inside:avoid"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;margin:0 auto 8px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#444;line-height:1.3">${m.role}</div><div style="font-size:10px;color:#0a5c30;margin-top:2px">${m.yrs || ""} yrs exp.</div>${assign?.pocId === m.name ? `<div style="margin-top:4px;color:#f59e0b;font-size:10px;font-weight:700">★ Primary Contact</div>` : ""}</div>`,
          )
          .join("")}</div>
<div style="margin-top:24px;padding:16px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px">
  <p style="font-size:13px;font-weight:700;color:#0a5c30;margin-bottom:8px">Team Communication Protocol</p>
  <table style="width:100%;font-size:12px;border-collapse:collapse">
    <tr><td style="padding:4px 0;font-weight:600;width:30%">Primary POC</td><td style="padding:4px 0">${pocName} — ${pocMember?.role || "President / Owner"}</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Project Status</td><td style="padding:4px 0">Weekly OAC meeting; written minutes within 24 hours</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Emergency</td><td style="padding:4px 0">24/7 Hotline: ${COMPANY.phone}</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Billing Inquiries</td><td style="padding:4px 0">Monthly AIA payment applications with detailed backup</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Daily Reports</td><td style="padding:4px 0">Posted to owner dashboard by 10:00 AM daily</td></tr>
    <tr><td style="padding:4px 0;font-weight:600">Schedule Updates</td><td style="padding:4px 0">3-week look-ahead updated weekly; CPM update monthly</td></tr>
  </table>
</div></section>`;

      // ── Page 23: Executive Summary ──
      case 23:
        return `<section class="pd-page"><h2 class="pd-h">Executive Summary</h2>
<p style="line-height:1.8;margin-bottom:16px">Green Touch Builders is pleased to submit this comprehensive proposal for <b>${proj.name}</b> on behalf of <b>${proj.client}</b>. Our approach combines deep local experience across the DMV market, a disciplined pre-construction process that identifies and eliminates risk before construction begins, and a proven team of Class A licensed professionals who have delivered over 1,000 commercial projects. We are confident that Green Touch Builders represents the lowest-risk, highest-value path to a successful project.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0">
  <div style="background:linear-gradient(135deg,#063b1f,#0a5c30);color:#fff;border-radius:8px;padding:16px">
    <div style="font-size:11px;opacity:0.8;text-transform:uppercase;letter-spacing:0.05em">Proposed Budget</div>
    <div style="font-size:26px;font-weight:800">${money(total)}</div>
    <div style="font-size:11px;opacity:0.8;margin-top:2px">Including 9% General Conditions</div>
  </div>
  <div style="background:linear-gradient(135deg,#063b1f,#0a5c30);color:#fff;border-radius:8px;padding:16px">
    <div style="font-size:11px;opacity:0.8;text-transform:uppercase;letter-spacing:0.05em">Schedule Duration</div>
    <div style="font-size:26px;font-weight:800">${totalWeeks} Weeks</div>
    <div style="font-size:11px;opacity:0.8;margin-top:2px">From Notice to Proceed</div>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:14px">
    <div style="font-size:11px;color:#0a5c30;font-weight:600;text-transform:uppercase">Project Size</div>
    <div style="font-size:22px;font-weight:800;color:#0a5c30">${(proj.sqft || 0).toLocaleString()} SF</div>
    <div style="font-size:11px;color:#333">~$${Math.round((total * 1000000) / (proj.sqft || 1000)).toLocaleString()}/SF</div>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:14px">
    <div style="font-size:11px;color:#0a5c30;font-weight:600;text-transform:uppercase">Delivery Method</div>
    <div style="font-size:22px;font-weight:800;color:#0a5c30">${proj.type}</div>
    <div style="font-size:11px;color:#333">${COMPANY.license}</div>
  </div>
</div>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Why Green Touch Builders?</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:14px">
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> Ownership-led: ${pocName} personally oversees this engagement</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> 12% average documented VE savings</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> 1,000+ projects completed, 80%+ repeat clients</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> Zero lost-time incidents on repeat client projects</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> Real-time owner dashboard with daily photo logs</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> Self-perform capability on key trades</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> Occupied renovation specialists</div>
  <div style="font-size:11px;line-height:1.6"><b style="color:#0a5c30">✓</b> Approved vendor: CBRE, Peterson Companies</div>
</div>
<p style="font-size:11px;color:#555;margin-top:14px;font-style:italic">This executive summary provides a high-level overview. Detailed information for every category is found in the corresponding sections of this proposal.</p></section>`;

      // ── Page 24: Project Understanding ──
      case 24:
        return `<section class="pd-page"><h2 class="pd-h">Project Understanding</h2>
<p style="line-height:1.8;margin-bottom:6px"><b>${proj.name}</b> — Prepared for <b>${proj.client}</b></p>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders has thoroughly reviewed the project documents, drawings, and specifications provided by the Owner and/or Owner's design team. We understand that this project involves approximately <b>${(proj.sqft || 0).toLocaleString()} SF</b> of ${(proj.type || "construction").toLowerCase()} delivery and carries a construction budget of approximately <b>${money(proj.budget)}</b>. Our proposal reflects a comprehensive understanding of the scope, site conditions, and owner requirements for this facility.</p>
<div style="margin:16px 0;padding:14px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px">
  <p style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:8px">Scope of Work Summary</p>
  <p style="font-size:12px;color:#333;line-height:1.8">Green Touch Builders will provide complete construction services for ${proj.name}, including but not limited to: all general conditions, site preparation, foundations and structural systems, building envelope, MEP systems (mechanical, electrical, plumbing), fire protection, interior finishes, and project closeout. The Work encompasses all CSI MasterFormat divisions as detailed in the Scope Matrix (Section 25) and Budget (Section 15).</p>
</div>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Existing Conditions & Key Considerations</p>
<ul style="line-height:2.0;font-size:12px">
  <li><b>Site Access & Logistics:</b> We have evaluated site access, staging areas, and traffic flow. Our logistics plan ensures minimal disruption to surrounding operations and maintains required egress paths throughout construction.</li>
  <li><b>${proj.type === "Occupied Reno" ? "Occupied Environment:" : "Construction Environment:"}</b> ${proj.type === "Occupied Reno" ? "Work will be carefully phased to maintain business operations. Dust containment, noise control, and after-hours work protocols will be implemented as needed. Temporary partitions and negative air pressure will protect occupied zones." : "The project site will be secured with perimeter fencing, designated contractor parking, and controlled access points per our site-specific safety plan."}</li>
  <li><b>Utility Coordination:</b> Existing utility services will be identified and protected. New service connections will be coordinated with local utility providers during pre-construction to avoid schedule delays.</li>
</ul>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Schedule Challenges & Long-Lead Procurement</p>
<p style="font-size:12px;line-height:1.8;margin-bottom:12px">The ${totalWeeks}-week schedule is achievable with proactive procurement management. We have identified the following items as potential long-lead procurements that will be ordered during pre-construction to protect the critical path:</p>
<ul style="line-height:1.8;font-size:12px">
  <li>Structural steel (8–12 week lead time typical)</li>
  <li>Custom glazing and storefront systems (8–10 weeks)</li>
  <li>HVAC equipment — RTUs, AHUs, chillers (10–14 weeks)</li>
  <li>Electrical switchgear and panels (10–16 weeks)</li>
  <li>Specialty finishes and custom millwork (6–10 weeks)</li>
  <li>Elevators/escalators, if applicable (14–20 weeks)</li>
</ul>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Our pre-construction team will develop a detailed procurement log with target order dates for all long-lead items during the first two weeks of the pre-construction phase. Letters of Intent will be issued to secure manufacturing slots as soon as the budget is approved.</p></section>`;

      // ── Page 25: Scope Matrix ──
      case 25:
        return `<section class="pd-page"><h2 class="pd-h">Scope Matrix</h2>
<p style="font-size:12px;color:#333;margin-bottom:12px">The following matrix identifies the scope inclusion status for each CSI MasterFormat division on ${proj.name}. "Included" indicates the work is carried in Green Touch Builders' proposal. "By Subcontractor" indicates the work is included and will be executed by a qualified trade partner. Items marked "Owner Budget" are not included in our proposal and should be carried in the Owner's budget separately.</p>
<table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff">
    <th style="text-align:left;padding:7px 10px;font-size:11px">Div</th>
    <th style="text-align:left;padding:7px 10px;font-size:11px">Description</th>
    <th style="text-align:center;padding:7px 10px;font-size:11px">Included</th>
    <th style="text-align:center;padding:7px 10px;font-size:11px">Execution</th>
    <th style="text-align:right;padding:7px 10px;font-size:11px">Budget Allocation</th>
  </tr></thead>
  <tbody>${CSI.map(
          (d) => {
            const execLabel = d.code === "06" ? "Self-Perform" : "Subcontractor";
            const execColor = d.code === "06" ? "#f59e0b" : "#0a5c30";
            return `<tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">${d.code}</td><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.name}</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:700">✓ Included</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;font-weight:600;color:${execColor}">${execLabel}</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">$${(proj.budget * d.pct).toFixed(1)}M</td></tr>`;
          },
        ).join("")}</tbody>
</table>
<div style="margin-top:14px;padding:12px;background:#fefce8;border:1px solid #fde68a;border-radius:8px">
  <p style="font-size:12px;font-weight:700;color:#92400e;margin-bottom:4px">Scope Notes</p>
  <p style="font-size:11px;color:#333;line-height:1.7">All divisions marked "Included" are carried in the Green Touch Builders proposal total of <b>${money(total)}</b>. Divisions 01 (General Requirements) and 06 (Wood, Plastics & Composites including rough and finish carpentry) are self-performed by Green Touch Builders' in-house crews. All other divisions are competitively bid to our pre-qualified subcontractor network. Detailed scope narratives for each division are available in the full contract documents. See Section 26 (Exclusions) for items specifically excluded from scope.</p>
</div></section>`;

      // ── Page 26: Exclusions ──
      case 26:
        return `<section class="pd-page"><h2 class="pd-h">Exclusions</h2>
<p style="line-height:1.8;margin-bottom:14px">The following items are specifically <b>excluded</b> from Green Touch Builders' scope of work and proposal pricing for ${proj.name}. These items, if required, should be carried in the Owner's budget, procured directly by the Owner, or addressed through a separate contract or change order. If any excluded item is required to be included in Green Touch's scope, we are happy to provide pricing upon request.</p>
<table style="width:100%;border-collapse:collapse;margin:12px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:8px 10px;font-size:11px">#</th><th style="text-align:left;padding:8px 10px;font-size:11px">Excluded Item</th><th style="text-align:left;padding:8px 10px;font-size:11px">Notes</th></tr></thead>
  <tbody>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">1</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Building Permits & Impact Fees</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Permit costs, plan review fees, and impact/connection fees paid directly by Owner or reimbursable</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">2</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Owner-Furnished Equipment & Materials</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">FF&E, IT equipment, specialty equipment unless specifically noted in scope</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">3</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Furniture, Fixtures & Equipment (FF&E)</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">All furniture, window treatments, accessories, and moveable equipment</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">4</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">IT/Data Cabling (Beyond Rough-In)</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Empty conduit and back boxes provided; cable pulls, termination, and testing by Owner's vendor</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">5</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Security & Access Control Systems</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Rough-in only for conduits/back boxes; equipment and programming by Owner's vendor</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">6</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Landscaping & Irrigation (Beyond 5ft)</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Site improvements, landscaping, irrigation, and hardscaping beyond 5ft of building foundation</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">7</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Hazardous Material Abatement</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Asbestos, lead paint, mold remediation, contaminated soil — by Owner's licensed abatement contractor</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">8</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Solar Panels / Renewable Energy Systems</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Photovoltaic panels, inverters, battery storage, and associated specialty equipment</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">9</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Specialty Testing & Commissioning</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Building envelope commissioning, LEED/WELL certification fees, acoustic testing, air balance beyond standard</td></tr>
    <tr><td style="padding:6px 10px;">10</td><td style="padding:6px 10px;font-weight:600">Overtime / Premium Time</td><td style="padding:6px 10px;font-size:11px">Pricing assumes standard business hours; overtime/premium labor for schedule acceleration is excluded</td></tr>
  </tbody>
</table>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">This exclusion list is not exhaustive and should be read in conjunction with the full contract documents and scope narrative. Any item not specifically listed as included in Green Touch Builders' proposal shall be considered excluded unless otherwise agreed in writing. The Owner is encouraged to review this list carefully and discuss any items that may need to be added to scope.</p></section>`;

      // ── Page 27: Assumptions ──
      case 27:
        return `<section class="pd-page"><h2 class="pd-h">Assumptions</h2>
<p style="line-height:1.8;margin-bottom:14px">This proposal is based on the following assumptions. If actual conditions differ materially from any assumption listed below, Green Touch Builders reserves the right to adjust pricing, schedule, or scope through the change order process. We encourage the Owner to review these assumptions and raise any concerns before contract execution.</p>
<table style="width:100%;border-collapse:collapse;margin:12px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:8px 10px;font-size:11px">#</th><th style="text-align:left;padding:8px 10px;font-size:11px">Category</th><th style="text-align:left;padding:8px 10px;font-size:11px">Assumption</th></tr></thead>
  <tbody>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">1</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Pricing Validity</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Pricing is valid for 30 calendar days from ${today}. Material escalation clause applies beyond 90 days from proposal date.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">2</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Working Hours</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Standard business hours: Monday through Friday, 7:00 AM to 5:00 PM. Weekend, holiday, and overtime work at premium rates by prior agreement only.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">3</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Site Access</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Unrestricted site access during normal working hours. Adequate laydown and staging areas available at no additional cost.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">4</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Weather</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Normal weather conditions appropriate for construction activities in the Mid-Atlantic region. Weather-related delays extend schedule but do not add cost.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">5</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Material Availability</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Materials available at current market pricing. Significant price increases (>5%) for long-lead materials may trigger an escalation adjustment.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">6</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Existing Conditions</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Existing site and building conditions are as represented in the documents provided by the Owner and design team. Unknown latent conditions are addressed via change order.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">7</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Utility Services</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Water, sewer, electric, gas, and telecommunications services are available at the site boundary with adequate capacity. Utility connection charges are by Owner.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">8</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Hazardous Materials</td><td style="padding:6px 10px;border-bottom:1px solid #eee">No hazardous materials (asbestos, lead, mold, contaminated soil, underground storage tanks) will be encountered. Discovery triggers stop-work and change order.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">9</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Owner Decisions</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Timely owner review and approval of submittals (within 5 business days), shop drawings, and change orders. Delays in owner decisions may extend schedule.</td></tr>
    <tr><td style="padding:6px 10px;">10</td><td style="padding:6px 10px;font-weight:600">Subsurface Conditions</td><td style="padding:6px 10px;">Soil bearing capacity and subsurface conditions are suitable for the design foundation system as indicated in the geotechnical report. Differing site conditions are addressed via change order.</td></tr>
  </tbody>
</table>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">These assumptions are material to the pricing and schedule presented in this proposal. Deviations may result in cost or schedule adjustments. Green Touch Builders is committed to transparency — any assumption that proves inconsistent with actual conditions will be documented and discussed with the Owner promptly.</p></section>`;

      // ── Page 28: Safety Program ──
      case 28:
        return `<section class="pd-page"><h2 class="pd-h">Safety Program</h2>
<p style="line-height:1.8;margin-bottom:14px">Safety is the foundation of every Green Touch Builders project. We maintain a comprehensive, OSHA-compliant safety program that goes beyond regulatory minimums. Our program is led by a General Superintendent who holds OSHA 500 Trainer certification and is a licensed Master Electrician — bringing both safety expertise and deep technical knowledge to job-site hazard management.</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0">
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:14px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:6px">📋 Pre-Construction Safety</div>
    <ul style="font-size:11px;color:#333;line-height:1.8;padding-left:18px">
      <li>Site-specific safety plan developed before mobilization</li>
      <li>Subcontractor safety pre-qualification — 100% compliance rate</li>
      <li>Hazard identification and risk assessment for each phase</li>
      <li>Emergency action plan with site-specific evacuation routes</li>
    </ul>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:14px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:6px">🏗️ During Construction</div>
    <ul style="font-size:11px;color:#333;line-height:1.8;padding-left:18px">
      <li>Daily toolbox talks covering task-specific hazards</li>
      <li>Weekly documented safety inspections by Superintendent</li>
      <li>Monthly corporate safety audits by Safety Officer</li>
      <li>Personal protective equipment (PPE) 100% enforced</li>
      <li>Fall protection program — 6ft trigger height</li>
    </ul>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:14px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:6px">📊 Training & Certifications</div>
    <ul style="font-size:11px;color:#333;line-height:1.8;padding-left:18px">
      <li>OSHA 30-Hour — all supervisors and management</li>
      <li>OSHA 10-Hour — all field personnel</li>
      <li>First Aid/CPR — all superintendents and foremen</li>
      <li>Scaffold Competent Person, Fall Protection, Confined Space</li>
      <li>Annual OSHA refresher training for all staff</li>
    </ul>
  </div>
  <div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:14px">
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:6px">📈 Incident Response</div>
    <ul style="font-size:11px;color:#333;line-height:1.8;padding-left:18px">
      <li>Near-miss reporting and root-cause analysis</li>
      <li>Incident investigation within 24 hours</li>
      <li>Corrective action plan with documented follow-up</li>
      <li>OSHA 300 log maintained and posted annually</li>
    </ul>
  </div>
</div>
<p style="font-size:14px;font-weight:700;color:#0a5c30;margin-top:16px;margin-bottom:8px">Safety Performance Metrics</p>
<table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px;font-size:11px">Metric</th><th style="text-align:center;padding:7px 10px;font-size:11px">Green Touch</th><th style="text-align:center;padding:7px 10px;font-size:11px">Industry Average</th></tr></thead>
  <tbody>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Experience Modification Rate (EMR)</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:700">< 0.85</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">1.0</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">OSHA Recordable Incident Rate</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:700">0.8</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">3.1</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Lost Time Incident Rate</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30;font-weight:700">0.0 (since 2019)</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">1.2</td></tr>
    <tr><td style="padding:6px 10px;">Subcontractor Pre-Qualification Rate</td><td style="text-align:center;padding:6px 10px;color:#0a5c30;font-weight:700">100%</td><td style="text-align:center;padding:6px 10px;">Varies</td></tr>
  </tbody>
</table>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Safety data based on trailing 3-year average. Industry comparison data from BLS (Bureau of Labor Statistics) for NAICS 236220 — Commercial Building Construction. Our EMR below 1.0 qualifies Green Touch Builders for preferred insurance rates and demonstrates our commitment to workplace safety.</p></section>`;

      // ── Page 29: Quality Control Plan ──
      case 29:
        return `<section class="pd-page"><h2 class="pd-h">Quality Control Plan</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders' quality management system ensures that every project meets or exceeds the standards established in the contract documents, applicable codes, and manufacturer specifications. Our QC plan is not a checklist at the end of the project — it is an integrated, phased process that begins in pre-construction and continues through post-occupancy. The result: zero surprises at punch list time.</p>
<div style="margin:16px 0">
  <p style="font-size:14px;font-weight:700;color:#0a5c30;margin-bottom:10px">Phase 1: Pre-Construction QC</p>
  <table style="width:100%;border-collapse:collapse;font-size:12px;margin-bottom:14px">
    <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px;font-size:11px">Activity</th><th style="text-align:left;padding:7px 10px;font-size:11px">Description</th><th style="text-align:left;padding:7px 10px;font-size:11px">Responsible Party</th></tr></thead>
    <tbody>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Constructability Review</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Identify conflicts between disciplines; flag coordination issues; validate design intent vs. constructability</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Director of Pre-Construction</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Submittal Schedule</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Develop comprehensive submittal log with target dates tied to construction schedule</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Project Manager</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">QC Checklist Development</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Custom QC inspection checklists for each trade and milestone; mock-up requirements defined</td><td style="padding:6px 10px;border-bottom:1px solid #eee">Superintendent</td></tr>
      <tr><td style="padding:6px 10px;">Trade Partner Orientation</td><td style="padding:6px 10px;font-size:11px">Pre-installation conferences for major trades; QC expectations and tolerance standards communicated</td><td style="padding:6px 10px;">Superintendent / PM</td></tr>
    </tbody>
  </table>
  <p style="font-size:14px;font-weight:700;color:#0a5c30;margin-bottom:10px">Phase 2: Construction QC</p>
  <table style="width:100%;border-collapse:collapse;font-size:12px;margin-bottom:14px">
    <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px;font-size:11px">Activity</th><th style="text-align:left;padding:7px 10px;font-size:11px">Frequency</th><th style="text-align:left;padding:7px 10px;font-size:11px">Documentation</th></tr></thead>
    <tbody>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Daily Field Reports</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Daily</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Photos, manpower, weather, work performed, issues noted</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Milestone Inspections</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Per Phase</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Foundation, MEP rough-in, drywall close-up, finishes, punch</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Testing & Commissioning</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Per schedule</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Concrete, fire protection, HVAC TAB, electrical, envelope</td></tr>
      <tr><td style="padding:6px 10px;">Corrective Action</td><td style="padding:6px 10px;font-size:11px">As needed</td><td style="padding:6px 10px;font-size:11px">Non-conformance report, root cause, resolution, sign-off</td></tr>
    </tbody>
  </table>
  <p style="font-size:14px;font-weight:700;color:#0a5c30;margin-bottom:10px">Phase 3: Closeout & Post-Construction QC</p>
  <table style="width:100%;border-collapse:collapse;font-size:12px;margin-bottom:14px">
    <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px;font-size:11px">Activity</th><th style="text-align:left;padding:7px 10px;font-size:11px">Timing</th><th style="text-align:left;padding:7px 10px;font-size:11px">Deliverable</th></tr></thead>
    <tbody>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Pre-Punch Walkthrough</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">2 weeks before TCO</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Internal punch list; items resolved before owner walkthrough</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Owner Punch List</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">1 week before TCO</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Joint walkthrough; all items tracked to completion</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">O&M Manuals & As-Builts</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">At Substantial Completion</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Complete O&M binders, record drawings, warranty docs</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">Warranty Orientation</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">At turnover</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Walk-through with facilities team; warranty process explained</td></tr>
      <tr><td style="padding:6px 10px;border-bottom:1px solid #eee">30-Day Follow-Up</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">30 days post-occupancy</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Site visit to address any operational issues</td></tr>
      <tr><td style="padding:6px 10px;">11-Month Warranty Inspection</td><td style="padding:6px 10px;font-size:11px">Month 11</td><td style="padding:6px 10px;font-size:11px">Comprehensive inspection; warranty items addressed before expiration</td></tr>
    </tbody>
  </table>
</div>
<p style="font-size:11px;color:#555;margin-top:12px;font-style:italic">Green Touch Builders' commitment to quality extends beyond project completion. Our 11-month warranty inspection proactively identifies and resolves issues before the warranty expires — a practice that has earned us an 80%+ repeat client rate.</p></section>`;

      // ── Page 30: Communication Plan ──
      case 30:
        return `<section class="pd-page"><h2 class="pd-h">Communication Plan</h2>
<p style="line-height:1.8;margin-bottom:14px">Clear, structured communication is the backbone of every Green Touch Builders project. Our communication plan defines who communicates what, how often, and through which channels — ensuring that every stakeholder has the information they need, when they need it. There are no hidden issues and no month-end surprises on a Green Touch project.</p>
<table style="width:100%;border-collapse:collapse;margin:12px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff">
    <th style="text-align:left;padding:8px 10px;font-size:11px">Channel</th>
    <th style="text-align:center;padding:8px 10px;font-size:11px">Frequency</th>
    <th style="text-align:left;padding:8px 10px;font-size:11px">Participants</th>
    <th style="text-align:left;padding:8px 10px;font-size:11px">Purpose / Deliverable</th>
  </tr></thead>
  <tbody>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Weekly OAC Meeting</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Weekly</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Owner, Architect, Contractor PM, Superintendent</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Progress review, schedule update, RFI/submittal status, issues resolution. Written minutes distributed within 24 hours.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Daily Field Report</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Daily</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Superintendent → All stakeholders</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Photos, manpower, weather conditions, work performed, safety observations. Posted to owner dashboard by 10:00 AM.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">3-Week Look-Ahead</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Weekly</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Superintendent → Subcontractors, Owner</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Detailed schedule for next 3 weeks showing daily activities, manpower, and material deliveries.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">CPM Schedule Update</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Monthly</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">PM → Owner, Architect</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Updated CPM schedule reflecting actual progress; critical path and milestone analysis; variance narrative.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Monthly Pay Application</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Monthly</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">PM → Owner</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">AIA G702/G703 with detailed backup, schedule of values, stored materials, and lien waivers.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Change Order Proposal</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">As needed</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">PM → Owner</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Detailed scope, pricing, and schedule impact within 5 business days of discovery.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">RFI Response</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Within 2 business days</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">PM → Architect / Engineers</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Formal RFI logged in Procore/Bluebeam; response tracked; urgent items escalated for same-day resolution.</td></tr>
    <tr><td style="padding:6px 10px;border-bottom:1px solid #eee;font-weight:600">Owner Dashboard</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee">Real-Time</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Owner (24/7 access)</td><td style="padding:6px 10px;border-bottom:1px solid #eee;font-size:11px">Live schedule, budget burn-down, daily photos, submittal/RFI log, document library.</td></tr>
    <tr><td style="padding:6px 10px;font-weight:600">Emergency Contact</td><td style="text-align:center;padding:6px 10px;">24/7</td><td style="padding:6px 10px;font-size:11px">Owner → Green Touch</td><td style="padding:6px 10px;font-size:11px">24/7 hotline: ${COMPANY.phone}. Response within 1 hour for urgent site issues.</td></tr>
  </tbody>
</table>
<div style="margin-top:16px;padding:14px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px">
  <p style="font-size:13px;font-weight:700;color:#0a5c30;margin-bottom:6px">Escalation Protocol</p>
  <p style="font-size:12px;color:#333;line-height:1.7">Issues are escalated through a defined hierarchy to ensure timely resolution:</p>
  <p style="font-size:11px;color:#333;line-height:1.8;margin-top:4px"><b>Level 1:</b> Superintendent / Project Manager — day-to-day field issues, trade coordination, schedule adjustments<br><b>Level 2:</b> Director of Pre-Construction / General Superintendent — budget impacts, schedule critical path, subcontractor performance<br><b>Level 3:</b> ${pocName}, ${pocMember?.role || "President / Owner"} — contract-level decisions, major scope changes, dispute resolution</p>
</div></section>`;

      // ── Page 31: Change Order Process ──
      case 31:
        return `<section class="pd-page"><h2 class="pd-h">Change Order Process</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders uses a transparent, disciplined change order process designed to protect the Owner's budget and schedule. Every change — whether initiated by the Owner, design team, or discovered in the field — follows the same structured workflow. <b>No change order work proceeds without written Owner approval.</b> The only exception is for emergency conditions threatening life, safety, or property, where verbal approval is accepted with written confirmation within 48 hours.</p>
<ol style="margin:6px 0 6px 20px;line-height:2.2;font-size:12px">
  <li>
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:2px">Step 1: Identification & Documentation</div>
    <p style="font-size:11px;color:#333;margin:0;line-height:1.6">A potential change is identified — by the Owner, design team, subcontractor, or Green Touch field supervision. The scope is documented with a written description, reference to affected drawings/specifications, and photos where applicable. A Preliminary Change Notice (PCN) is issued to all parties within 24 hours of identification.</p>
  </li>
  <li>
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:2px">Step 2: Pricing & Schedule Analysis</div>
    <p style="font-size:11px;color:#333;margin:0;line-height:1.6">Green Touch prepares a detailed Change Order Proposal (COP) within <b>5 business days</b>. The proposal includes: itemized cost breakdown (labor, materials, equipment, subcontractor, overhead & profit), schedule impact analysis (critical path affected? how many days?), and technical justification. Pricing is validated against Green Touch's cost database and active subcontractor quotes.</p>
  </li>
  <li>
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:2px">Step 3: Owner Review</div>
    <p style="font-size:11px;color:#333;margin:0;line-height:1.6">Owner reviews the COP with support from Green Touch's PM. We encourage a <b>3-business-day evaluation period</b>. During this time, Green Touch is available to walk through every line item, answer questions, and explore value engineering alternatives that might reduce cost or schedule impact.</p>
  </li>
  <li>
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:2px">Step 4: Written Approval</div>
    <p style="font-size:11px;color:#333;margin:0;line-height:1.6">Owner provides <b>written authorization</b> (signed Change Order form, email confirmation from authorized representative, or DocuSign). The Change Order is assigned a sequential number and logged in the project's Change Order Log. Budget and schedule baselines are updated to reflect the approved change.</p>
  </li>
  <li>
    <div style="font-weight:700;color:#0a5c30;font-size:13px;margin-bottom:2px">Step 5: Execution & Closeout</div>
    <p style="font-size:11px;color:#333;margin:0;line-height:1.6">The change is incorporated into the work. All affected subcontractors receive written direction. The change is tracked through completion with QC inspection and closeout documentation. Final costs are reconciled against the approved COP, and any under-run is credited back to the Owner.</p>
  </li>
</ol>
<div style="margin-top:16px;padding:14px;background:#fefce8;border:1px solid #fde68a;border-radius:8px">
  <p style="font-size:12px;font-weight:700;color:#92400e;margin-bottom:4px">Change Order Principles</p>
  <ul style="font-size:11px;color:#333;line-height:1.8;padding-left:18px">
    <li>Transparent, line-item pricing — no lump-sum "allowances" that hide costs</li>
    <li>Overhead and profit clearly identified as separate line items</li>
    <li>Schedule impact explicitly stated — days added or logic changes to the critical path</li>
    <li>Cost savings from VE alternatives are passed through to the Owner (net of coordination costs)</li>
    <li>Change Order Log updated monthly and included in OAC meeting package</li>
    <li>Contingency drawdown tracked against approved contingency line item</li>
  </ul>
</div>
<p style="font-size:10px;color:#555;margin-top:8px;font-style:italic">Green Touch Builders' average change order rate is less than 3% of original contract value — well below the industry average of 5-8%, reflecting the thoroughness of our pre-construction process and accuracy of our initial pricing.</p></section>`;

      // ── Page 32: Warranty & Terms ──
      case 32:
        return `<section class="pd-page"><h2 class="pd-h">Warranty &amp; Terms</h2>
<p style="line-height:1.8;margin-bottom:14px">Green Touch Builders stands behind every project we deliver. Our warranty and terms framework is designed to protect the Owner's investment while establishing clear, fair expectations for both parties. All provisions below are incorporated into the final construction contract.</p>
<table style="width:100%;border-collapse:collapse;margin:12px 0;font-size:12px">
  <thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:8px 10px;font-size:11px">Provision</th><th style="text-align:left;padding:8px 10px;font-size:11px">Details</th></tr></thead>
  <tbody>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Workmanship Warranty</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">Green Touch Builders warrants all workmanship for a period of <b>one (1) year</b> from the date of Substantial Completion. During this period, Green Touch will repair or replace any defective workmanship at no cost to the Owner. This warranty covers labor and materials for Green Touch self-performed work and subcontractor-performed work. Excluded: normal wear and tear, Owner misuse, alterations by others, and items covered by separate manufacturer warranties.</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Manufacturer Warranties</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">All manufacturer warranties for equipment, materials, and systems (roofing, HVAC, windows, flooring, etc.) are <b>assigned to the Owner</b> at project closeout. Warranties are organized in a single binder with contact information, coverage periods, and claim procedures. Typical coverage periods range from 1 year (appliances) to 30 years (structural roofing).</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Payment Terms</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">Monthly progress payments based on AIA G702 Application and G703 Continuation Sheet. Payment due <b>net 30</b> from receipt of approved application. <b>10% retainage</b> withheld on the first 50% of the Work, reduced to <b>5% retainage</b> thereafter. Retainage released upon Substantial Completion, less 150% of the estimated cost to complete punch list items. Final payment due within 30 days of final completion and punch list sign-off.</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Insurance Requirements</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">$2M Commercial General Liability (per occurrence / $4M aggregate), $1M Automobile Liability, Workers Compensation (statutory limits), $5M Umbrella/Excess Liability. Owner named as <b>Additional Insured</b> on GL and Umbrella policies using ISO CG 20 10 and CG 20 37 forms. Waiver of Subrogation where permitted. Certificates provided within 10 business days of contract execution. Subcontractors must carry equal or greater limits.</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Indemnification</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">To the fullest extent permitted by law, Green Touch Builders shall indemnify and hold harmless the Owner from claims, damages, and expenses arising from the Contractor's performance of the Work, excluding claims arising from the Owner's sole negligence. This provision survives completion and acceptance of the Work.</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Dispute Resolution</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">Any claim, dispute, or controversy arising out of or relating to this agreement shall first be submitted to <b>non-binding mediation</b> with a mutually agreed-upon mediator. If mediation is unsuccessful within 60 days, the dispute shall be resolved by <b>binding arbitration</b> under the Construction Industry Arbitration Rules of the American Arbitration Association. Venue: Fairfax County, Virginia. The prevailing party is entitled to recover reasonable attorneys' fees and costs.</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Termination</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7"><b>Termination for Convenience:</b> Owner may terminate this agreement at any time with 30 days written notice. Contractor is entitled to payment for all Work completed through the termination date, plus reasonable demobilization costs, restocking fees, and overhead/profit on completed Work.<br><b>Termination for Cause:</b> Either party may terminate for material breach if the breaching party fails to cure within 10 days of written notice.</td></tr>
    <tr><td style="padding:8px 10px;border-bottom:1px solid #eee;font-weight:600;vertical-align:top">Governing Law</td><td style="padding:8px 10px;border-bottom:1px solid #eee;font-size:11px;line-height:1.7">This agreement shall be governed by and construed in accordance with the laws of the <b>Commonwealth of Virginia</b>. Exclusive venue for any legal proceedings shall be the state or federal courts of Fairfax County, Virginia.</td></tr>
    <tr><td style="padding:8px 10px;font-weight:600;vertical-align:top">Force Majeure</td><td style="padding:8px 10px;font-size:11px;line-height:1.7">Neither party shall be liable for delays or failure to perform due to causes beyond reasonable control, including but not limited to: acts of God, war, terrorism, epidemics, government orders, labor disputes not caused by the Contractor, material shortages beyond normal market fluctuations, and severe weather events exceeding historical norms for the project location.</td></tr>
  </tbody>
</table>
<div style="margin-top:16px;padding:14px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px">
  <p style="font-size:12px;font-weight:700;color:#0a5c30;margin-bottom:4px">11-Month Warranty Inspection</p>
  <p style="font-size:11px;color:#333;line-height:1.7">At month 11 of the warranty period, Green Touch Builders will conduct a comprehensive walkthrough inspection of all workmanship items at no cost to the Owner. Any warranty items identified will be addressed before the 12-month expiration — ensuring the Owner receives the full benefit of the warranty coverage.</p>
</div></section>`;

      default:
        return `<section class="pd-page"><h2 class="pd-h">${t.page}</h2></section>`;
    }
  }

  const orderedPages = pages.sort((a, b) => {
    const idxA = templatesOrder.indexOf(a.page);
    const idxB = templatesOrder.indexOf(b.page);
    return (idxA === -1 ? 999 : idxA) - (idxB === -1 ? 999 : idxB);
  });

  const sections = orderedPages.map((t) => pageHTML(t)).join("\n");
  return `<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>GTB Proposal ${no}</title>
<style>
@page{margin:0.75in;size:letter}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;color:#222;background:#fff;line-height:1.6;font-size:12pt;max-width:7in;margin:auto}
.pd-page{padding:20px 0;page-break-after:always;min-height:100vh}
.pd-cover{text-align:center;padding:80px 40px;background:linear-gradient(135deg,#084e26,#0a5c30);color:#fff;min-height:100vh;display:flex;flex-direction:column;justify-content:center;page-break-after:always}
.pd-cover img{max-height:60px;width:auto;display:block;margin:0 auto 20px}
.pd-cover-kicker{letter-spacing:6px;font-size:14pt;text-transform:uppercase;color:#66cc91;margin-bottom:30px}
.pd-cover-title{font-size:36pt;font-weight:900;margin-bottom:12px;color:#fff}
.pd-cover-sub{font-size:14pt;color:#ccf0da;margin-bottom:40px}
.pd-cover-meta{display:grid;grid-template-columns:1fr 1fr;gap:16px;max-width:400px;margin:0 auto 40px;font-size:11pt}
.pd-cover-meta div{display:flex;flex-direction:column}
.pd-cover-meta span{font-size:10pt;text-transform:uppercase;letter-spacing:.08em;color:#66cc91}
.pd-cover-meta b{font-size:18pt;color:#fff}
.pd-cover-foot{font-size:10pt;color:#66cc91;margin-top:60px}
.pd-h{font-size:18pt;font-weight:800;color:#0a5c30;margin-bottom:16px;border-bottom:2px solid #0a5c30;padding-bottom:8px;page-break-before:always}
.pd-page ul,.pd-page ol{margin:8px 0 8px 20px}
.pd-page li{margin:4px 0}
.pd-end{text-align:center;color:#555;font-size:11px;padding:30px}
table{width:100%;border-collapse:collapse}
thead th{background:#0a5c30;color:#fff;padding:8px}
td,th{padding:8px;border-bottom:1px solid #ddd}
@media print{
  .pd-page,.pd-cover{page-break-after:always}
  body{max-width:none;margin:0}
}
</style></head><body>
<div class="pd-cover">
  ${coverLogoHtml}
  <div class="pd-cover-kicker">${pset === "quick" ? "QUICK BID" : "CONSTRUCTION PROPOSAL"}</div>
  <h1 class="pd-cover-title">${proj.name}</h1>
  <div class="pd-cover-sub">Prepared exclusively for <b>${proj.client}</b></div>
  <div class="pd-cover-meta">
    <div><span>Proposal No.</span><b>${no}</b></div>
    <div><span>Date</span><b>${today}</b></div>
    <div><span>Project Value</span><b>${money(total)}</b></div>
    <div><span>Delivery</span><b>${proj.type}</b></div>
  </div>
  <div class="pd-cover-foot">${COMPANY.name} · ${COMPANY.license} · ${COMPANY.phone} · ${COMPANY.website}</div>
</div>
${sections}
<div class="pd-end">— End of Proposal ${no} —</div>
</body></html>`;
}