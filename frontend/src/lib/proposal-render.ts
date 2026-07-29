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
      case 2:
        return `<section class="pd-page"><h2 class="pd-h">Our Team</h2><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">${tm.map((m) => `<div style="text-align:center"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;margin:0 auto 6px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#666">${m.role}</div></div>`).join("")}</div></section>`;
      case 3:
        return `<section class="pd-page"><h2 class="pd-h">Table of Contents</h2><ol style="margin:4px 0 4px 20px">${pages.map((x) => `<li>${x.page}</li>`).join("")}</ol></section>`;
      case 4:
        return `<section class="pd-page"><h2 class="pd-h">Cover Letter</h2>${letterhead}<p>${today}</p><p><b>${proj.client}</b><br>Attn: Project Leadership</p><p>Dear ${proj.client} Team,</p><p>Thank you for the opportunity to present this proposal for <b>${proj.name}</b>. Green Touch Builders is a Class A general contractor serving Virginia, Washington DC, and Maryland, with deep experience in ${(proj.type || "construction").toLowerCase()} delivery across the commercial, financial, hospitality, and cultural sectors.</p><p>We have assembled a dedicated team led by our ownership and pre-construction leadership, and we have structured this proposal to give you a clear, transparent view of scope, cost, schedule, and the risk controls that protect your investment.</p><p>Respectfully,<br><b>${pocName}</b><br>${pocMember?.role || "President & Owner"}, Green Touch Builders</p></section>`;
      case 5:
        return `<section class="pd-page"><h2 class="pd-h">Company Overview</h2><p>${COMPANY.name} is a Class A general contractor (${COMPANY.license}) delivering complex commercial construction across the DMV. We specialize in ${COMPANY.services.join(", ").toLowerCase()}.</p><p>Repeat clients — including ${COMPANY.clients.slice(0, 5).join(", ")} — return to Green Touch because we deliver on time and under budget without surprises.</p><p><b>Differentiators:</b></p><ul><li>Ownership personally oversees every proposal and pre-construction engagement.</li><li>Value engineering averages 12% in documented client savings.</li><li>Real-time project dashboards keep owners informed at every stage.</li><li>Occupied-renovation expertise minimizes disruption to active operations.</li></ul></section>`;
      case 6:
        return `<section class="pd-page"><h2 class="pd-h">Organizational Chart</h2><div style="display:flex;flex-direction:column;gap:10px;align-items:center"><div style="background:#0a5c30;color:#fff;padding:8px 14px;border-radius:8px;font-weight:600">${pocName} — ${pocMember?.role || "President / Owner"}</div><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">${tm.filter((m) => ["Chief Estimator", "Director of Pre-Construction", "General Superintendent"].includes(m.role)).map((m) => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">${m.name} — ${m.role}</div>`).join("")}</div><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">${tm.filter((m) => !["Chief Estimator", "Director of Pre-Construction", "General Superintendent", "President / Owner"].includes(m.role)).map((m) => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">${m.name} — ${m.role}</div>`).join("") || '<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">Project Team</div>'}</div></div></section>`;
      case 7:
        return `<section class="pd-page"><h2 class="pd-h">Low-Risk Delivery Approach</h2><p>We earn the lowest-risk path to completion through disciplined pre-construction:</p><ul><li><b>Constructability review</b> — identify conflicts and optimize systems during design.</li><li><b>Value engineering</b> — validate every line item against current subcontractor pricing.</li><li><b>Logistics & phasing plan</b> — protect occupied operations and maintain access.</li><li><b>Contingency discipline</b> — a transparent, disclosed contingency, not padded line items.</li></ul></section>`;
      case 8:
        return `<section class="pd-page"><h2 class="pd-h">Technical Competence</h2><p>Green Touch is fluent across the full CSI MasterFormat spectrum:</p><div style="display:flex;flex-wrap:wrap;gap:6px">${CSI.map((d) => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${d.code} · ${d.name}</span>`).join("")}</div></section>`;
      case 9:
        return `<section class="pd-page"><h2 class="pd-h">Pre-Construction Approach</h2><ol style="margin:6px 0 6px 20px"><li><b>Discovery</b> — understand program, budget targets, and success criteria.</li><li><b>Constructability & Design Coordination</b> — resolve conflicts before pricing.</li><li><b>Estimating & Subcontractor Outreach</b> — market-true CSI budget.</li><li><b>Value Engineering</b> — identify savings without sacrificing intent.</li><li><b>Scheduling & Logistics</b> — CPM schedule and phasing plan.</li><li><b>Proposal & Mobilization</b> — transparent proposal, clean handoff to field.</li></ol></section>`;
      case 10:
        return `<section class="pd-page"><h2 class="pd-h">Team Bios</h2>${tm.map((m) => `<div style="border-top:1px solid #eee;padding:14px 0"><div style="font-size:15px;font-weight:700">${m.name} — ${m.role} <span style="color:#0a5c30;font-size:11px">${m.yrs} yrs</span></div><p style="margin:6px 0">${m.bio || ""}</p><div style="display:flex;flex-wrap:wrap;gap:5px;margin:8px 0">${(m.certs || []).concat(m.spec || []).map((c: string) => `<span style="font-size:10px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:2px 7px;border-radius:10px">${c}</span>`).join("")}</div>${m.cap ? `<p style="font-style:italic;color:#444;margin-top:6px">"${m.cap}"</p>` : ""}</div>`).join("")}</section>`;
      case 11:
        return `<section class="pd-page"><h2 class="pd-h">Client List</h2><div style="display:flex;flex-wrap:wrap;gap:6px">${COMPANY.clients.map((c) => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${c}</span>`).join("")}</div><p style="margin-top:14px">Sectors: ${COMPANY.sectors.join(" · ")}</p></section>`;
      case 12:
        return `<section class="pd-page"><h2 class="pd-h">Project Experience Portfolio</h2><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">${EXP.map((e) => `<div style="border:1px solid #ddd;border-radius:8px;padding:12px"><div style="font-weight:700">${e.name}</div><div style="color:#0a5c30;font-size:12px">${e.client}</div><div style="display:flex;justify-content:space-between;font-size:11px;color:#555;margin-top:6px"><span>${e.type}</span><span>${e.year}</span><span style="font-weight:700;color:#0a5c30">${e.value}</span></div></div>`).join("")}</div></section>`;
      case 13:
        return `<section class="pd-page"><h2 class="pd-h">References</h2><p>Provided upon request for short-listed clients. Representative past owners include Wells Fargo, EDENS, Troon Golf, UA Companies, and Lauer Commercial.</p></section>`;
      case 14:
        return `<section class="pd-page"><h2 class="pd-h">Proposal Letter</h2><p>Green Touch Builders hereby proposes to furnish all labor, materials, equipment, and coordination necessary to complete <b>${proj.name}</b> for <b>${proj.client}</b> in accordance with the contract documents, for a total proposed price of <b>${money(total)}</b> (${proj.type} delivery).</p><p>This proposal is valid for 30 days from ${today}. Pricing excludes owner-furnished items, permits, and utility connections unless noted.</p></section>`;
      case 15: {
        const rows = CSI.map(
          (d) =>
            `<tr><td>${d.code}</td><td>${d.name}</td><td style="text-align:right">$${(proj.budget * d.pct).toFixed(1)}M</td><td style="text-align:right">${Math.round(d.pct * 100)}%</td></tr>`,
        ).join("");
        return `<section class="pd-page"><h2 class="pd-h">Budget / Estimate (CSI)</h2><table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Div</th><th style="text-align:left;padding:7px 10px">Description</th><th style="text-align:right;padding:7px 10px">Amount</th><th style="text-align:right;padding:7px 10px">%</th></tr></thead><tbody>${rows}<tr style="font-weight:700;background:#f3faf5"><td></td><td>Construction Subtotal</td><td style="text-align:right">${money(proj.budget)}</td><td style="text-align:right">100%</td></tr><tr><td>01</td><td>General Conditions (9%)</td><td style="text-align:right">${money(gc)}</td><td style="text-align:right">9%</td></tr><tr style="font-weight:800;background:#eafaf0"><td></td><td><b>Proposal Total</b></td><td style="text-align:right"><b>${money(total)}</b></td><td></td></tr></tbody></table><p style="font-size:10px;color:#888;margin-top:8px;font-style:italic">Estimate based on current market conditions and Green Touch cost database. Final pricing confirmed at subcontractor buy-out.</p></section>`;
      }
      case 16: {
        let wk = 0;
        const srows = PHASES.map((ph) => {
          const s = wk + 1;
          wk += ph.wks;
          return `<tr><td>${ph.name}</td><td style="text-align:right">Wk ${s}–${wk}</td><td style="text-align:right">${ph.wks} wks</td></tr>`;
        }).join("");
        return `<section class="pd-page"><h2 class="pd-h">Project Schedule</h2><table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Phase</th><th style="text-align:right;padding:7px 10px">Window</th><th style="text-align:right;padding:7px 10px">Duration</th></tr></thead><tbody>${srows}<tr style="font-weight:800;background:#eafaf0"><td><b>Total</b></td><td></td><td style="text-align:right"><b>${totalWeeks} wks</b></td></tr></tbody></table></section>`;
      }
      case 17:
        return `<section class="pd-page"><h2 class="pd-h">General Conditions</h2><ul><li>Project meetings weekly; minutes distributed to owner.</li><li>Subcontractor default insurance, bonds, and licensing verified prior to mobilization.</li><li>RFIs responded to within 2 business days.</li><li>Daily reports and photo documentation uploaded to owner dashboard.</li><li>Quality control inspections at each milestone.</li><li>Safety program per OSHA 30-Hour and site-specific plan.</li><li>Change orders documented, priced, and approved before execution.</li></ul></section>`;
      case 18: {
        const contractRows = [
          ["Contractor", COMPANY.name],
          ["License", COMPANY.license],
          ["Project", proj.name],
          ["Client", proj.client],
          ["Delivery Method", proj.type],
          ["Proposed Price", `<b>${money(total)}</b>`],
          ["Term", `${totalWeeks} weeks est.`],
          ["Payment Terms", "Monthly AIA G702/703, net 30"],
          ["SQFT", `${(proj.sqft || 0).toLocaleString()} SF`],
          ["Proposal No.", no],
          ["Date", today],
          [
            "Valid Until",
            new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toLocaleDateString("en-US", {
              year: "numeric",
              month: "long",
              day: "numeric",
            }),
          ],
        ];
        return `<section class="pd-page"><h2 class="pd-h">Contract Summary</h2><table style="width:100%;border-collapse:collapse;font-size:12px"><tbody>${contractRows
          .map(
            ([label, val]) =>
              `<tr><td style="padding:7px 10px;border-bottom:1px solid #eee;font-weight:600;width:40%">${label}</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${val}</td></tr>`,
          )
          .join("")}</tbody></table><div style="margin-top:24px;padding:16px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px"><p style="font-size:13px;font-weight:700;margin-bottom:8px;color:#0a5c30">Scope of Work</p><p style="font-size:12px;color:#333;line-height:1.7">Green Touch Builders agrees to provide all labor, materials, equipment, supervision, and coordination necessary for the complete construction of <b>${proj.name}</b> for <b>${proj.client}</b> located at the project site. The Work includes but is not limited to all divisions of work as outlined in the proposal budget, general conditions, and associated scope documents. ${COMPANY.name} will perform the Work in accordance with the contract documents, drawings, specifications, and all applicable codes and regulations for the sum of <b>${money(total)}</b>.</p></div><div style="margin-top:16px;padding:16px;background:#fefce8;border:1px solid #fde68a;border-radius:8px"><p style="font-size:13px;font-weight:700;margin-bottom:8px;color:#92400e">Key Terms &amp; Conditions</p><ul style="font-size:12px;color:#333;line-height:1.8;padding-left:20px"><li>Payment: Monthly AIA G702/G703 applications with 10% retainage until 50% completion, then retainage reduced to 5%.</li><li>Schedule of Values to be submitted within 14 days of Notice to Proceed.</li><li>Substantial Completion: ${totalWeeks} weeks from NTP, subject to weather and change orders.</li><li>Warranty: 1-year workmanship, manufacturer warranties assigned to Owner.</li><li>Insurance: $2M GL, $1M Auto, Workers Comp statutory, $5M Umbrella.</li><li>Change Orders: Written approval required before execution. Time and material with prior authorization for emergency changes.</li><li>Retainage: 10% held until 50% completion, reduced to 5% thereafter.</li><li>Termination: Either party may terminate with 30 days written notice.</li><li>Governing Law: Virginia.</li></ul></div></section>`;
      }
      case 19:
        return `<section class="pd-page"><h2 class="pd-h">Qualified Subcontractors</h2><p>Trade partners are pre-vetted for license, insurance, and performance history:</p><div style="display:flex;flex-wrap:wrap;gap:6px">${[
          "Concrete",
          "Steel / Metals",
          "Carpentry",
          "Roofing & Waterproofing",
          "Glazing",
          "Drywall & Finishes",
          "Plumbing",
          "HVAC",
          "Electrical",
          "Fire Protection",
          "Security",
          "Low Voltage",
        ]
          .map(
            (s) =>
              `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${s}</span>`,
          )
          .join("")}</div></section>`;
      case 20:
        return `<section class="pd-page"><h2 class="pd-h">Certificate of Insurance</h2><table style="width:100%;border-collapse:collapse;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Coverage</th><th style="text-align:right;padding:7px 10px">Limit</th></tr></thead><tbody><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Commercial General Liability</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">$2,000,000 / $4,000,000</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Automobile Liability</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">$1,000,000</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Workers Compensation</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">Statutory</td></tr><tr><td style="padding:7px 10px">Umbrella / Excess</td><td style="text-align:right;padding:7px 10px">$5,000,000</td></tr></tbody></table><p style="font-size:10px;color:#888;margin-top:8px;font-style:italic">Certificates issued naming ${proj.client} as additional insured upon award.</p></section>`;
      case 21:
        return `<section class="pd-page"><h2 class="pd-h">Acceptance &amp; Signature</h2><p>By signing below, ${proj.client} accepts Proposal ${no} for ${money(total)} and authorizes Green Touch Builders to proceed per the contract documents.</p><div style="display:flex;gap:30px;margin-top:40px;flex-wrap:wrap"><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>${proj.client} — Authorized Signature</div></div><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>Date</div></div><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>${COMPANY.name} — ${pocName}</div></div></div></section>`;
      case 22:
        return `<section class="pd-page"><h2 class="pd-h">Your GreenTouch Team</h2><div style="display:flex;flex-wrap:wrap;gap:16px;justify-content:center">${tm
          .map(
            (m) =>
              `<div style="text-align:center;width:120px"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;margin:0 auto 8px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#666">${m.role}</div>${assign?.pocId === m.name ? `<div style="margin-top:4px;color:#f59e0b;font-size:10px;font-weight:700">★ POC</div>` : ""}</div>`,
          )
          .join("")}</div></section>`;
      case 23:
        return `<section class="pd-page"><h2 class="pd-h">Executive Summary</h2><p>Green Touch Builders is pleased to submit this proposal for <b>${proj.name}</b>. Our approach combines deep local experience, disciplined pre-construction, and a proven team to deliver a successful project for <b>${proj.client}</b>.</p><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0"><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Budget</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${money(total)}</div></div><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Schedule</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${totalWeeks} wks</div></div><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Size</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${(proj.sqft || 0).toLocaleString()} SF</div></div><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Delivery</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${proj.type}</div></div></div><p><b>Key Differentiators:</b></p><ul><li>${pocName} personally oversees this proposal as ${pocMember?.role || "lead"}.</li><li>Our pre-construction process identifies savings before construction begins.</li><li>We deliver occupied renovations with zero business interruption.</li><li>Real-time project dashboards for complete transparency.</li></ul></section>`;
      case 24:
        return `<section class="pd-page"><h2 class="pd-h">Project Understanding</h2><p><b>${proj.name}</b> — ${proj.client}</p><p>Green Touch Builders has reviewed the project documents and understands the full scope of ${(proj.type || "construction").toLowerCase()} delivery for this ${(proj.sqft || 0).toLocaleString()} SF facility. Our proposal reflects a thorough understanding of existing conditions, owner requirements, and the logistical challenges specific to this project.</p><p><b>Project Scope:</b> ${proj.type} construction including all associated trades, general conditions, and closeout documentation as detailed in the budget section.</p><p><b>Key Challenges &amp; Approach:</b> We have identified the critical path items and long-lead procurements needed to maintain the ${totalWeeks}-week schedule.</p></section>`;
      case 25:
        return `<section class="pd-page"><h2 class="pd-h">Scope Matrix</h2><p style="font-size:12px;color:#666;margin-bottom:10px">CSI MasterFormat divisions with scope inclusion for ${proj.name} (${money(proj.budget)})</p><table style="width:100%;border-collapse:collapse;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Div</th><th style="text-align:left;padding:7px 10px">Description</th><th style="text-align:center;padding:7px 10px">Included</th><th style="text-align:right;padding:7px 10px">Budget</th></tr></thead><tbody>${CSI.map(
          (d) =>
            `<tr><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.code}</td><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.name}</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30">✓</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$${(proj.budget * d.pct).toFixed(1)}M</td></tr>`,
        ).join("")}</tbody></table></section>`;
      case 26:
        return `<section class="pd-page"><h2 class="pd-h">Exclusions</h2><p>The following items are excluded from this proposal unless specifically noted otherwise:</p><ul><li>Owner-furnished equipment and materials</li><li>Building permits, impact fees, and utility connection charges</li><li>Furniture, fixtures, and equipment (FF&amp;E)</li><li>IT/data cabling (beyond rough-in)</li><li>Security systems (beyond rough-in)</li><li>Landscaping and site improvements beyond 5ft of foundation</li><li>Hazardous material abatement</li><li>Solar panels / renewable energy systems</li><li>Specialty testing and commissioning beyond standard</li><li>Overtime or premium time for schedule acceleration</li></ul></section>`;
      case 27:
        return `<section class="pd-page"><h2 class="pd-h">Assumptions</h2><p>This proposal is based on the following assumptions:</p><ul><li>Pricing valid for 30 days from ${today}.</li><li>Normal business hours (M-F, 7am-5pm). Weekend work at premium rates.</li><li>Unrestricted site access during normal hours.</li><li>Weather conditions appropriate for construction activities.</li><li>Materials available at current market pricing; escalation clause applies beyond 90 days.</li><li>Existing conditions are as represented in provided documents.</li><li>Utility services available at site boundary.</li><li>No hazardous materials encountered during construction.</li></ul></section>`;
      case 28:
        return `<section class="pd-page"><h2 class="pd-h">Safety Program</h2><p>Green Touch Builders maintains a comprehensive safety program in full compliance with OSHA 1926 standards:</p><ul><li>Site-specific safety plan developed before mobilization.</li><li>Daily toolbox talks covering task-specific hazards.</li><li>Weekly safety inspections by site superintendent.</li><li>Monthly safety audits by corporate safety officer.</li><li>EMR below 0.85 — among the best in the industry.</li><li>Zero lost-time incidents target on every project.</li><li>Subcontractor safety pre-qualification program.</li></ul></section>`;
      case 29:
        return `<section class="pd-page"><h2 class="pd-h">Quality Control Plan</h2><p>Our quality management process ensures every project meets or exceeds expectations:</p><ul><li><b>Pre-Construction:</b> Constructability review, submittal schedule, QC checklist development.</li><li><b>During Construction:</b> Daily reports with photos, milestone inspections, testing &amp; commissioning.</li><li><b>Closeout:</b> Comprehensive punch list, O&amp;M manual delivery, warranty orientation.</li><li><b>Post-Construction:</b> 30-day follow-up, 11-month warranty inspection, ongoing support.</li></ul></section>`;
      case 30:
        return `<section class="pd-page"><h2 class="pd-h">Communication Plan</h2><ul><li>Weekly progress meetings with written minutes distributed within 24 hours.</li><li>Daily field reports with progress photos uploaded to shared dashboard.</li><li>RFI response within 2 business days.</li><li>24/7 emergency contact: ${COMPANY.phone}.</li><li>Monthly AIA G702/G703 payment applications with detailed backup.</li><li>Change order proposals within 5 business days of discovery.</li><li>Owner portal with real-time schedule, budget, and document access.</li></ul></section>`;
      case 31:
        return `<section class="pd-page"><h2 class="pd-h">Change Order Process</h2><p>Green Touch uses a transparent, disciplined change order process:</p><ol><li><b>Discovery</b> — Change identified and documented with scope description.</li><li><b>Pricing</b> — Detailed proposal submitted within 5 business days.</li><li><b>Review</b> — Owner reviews with 3-day evaluation period.</li><li><b>Approval</b> — Written authorisation required before work proceeds.</li><li><b>Execution</b> — Change incorporated with full documentation.</li></ol><p>Emergency changes: Verbal approval accepted, written confirmation within 48 hours.</p></section>`;
      case 32:
        return `<section class="pd-page"><h2 class="pd-h">Warranty &amp; Terms</h2><div style="margin-bottom:14px"><p style="font-weight:700">Workmanship Warranty</p><p>${COMPANY.name} warrants workmanship for 1 year from Substantial Completion. All manufacturer warranties for equipment and materials are assigned to the Owner.</p></div><div style="margin-bottom:14px"><p style="font-weight:700">Payment Terms</p><p>Monthly AIA G702/G703 applications. Net 30. 10% retainage on first 50% of work, reducing to 5% thereafter. Final payment upon completion and punch-list sign-off.</p></div><div style="margin-bottom:14px"><p style="font-weight:700">Insurance Requirements</p><p>$2M Commercial General Liability, $1M Auto Liability, Workers Comp (statutory), $5M Umbrella/Excess. Additional insured endorsements provided for Owner.</p></div><div><p style="font-weight:700">Dispute Resolution</p><p>Any disputes arising from this agreement shall first be submitted to mediation. If unresolved, binding arbitration per AAA Construction Industry Rules. Venue: Fairfax County, Virginia.</p></div></section>`;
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
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter',Arial,sans-serif;color:#111;background:#fff;line-height:1.55;font-size:13px}
.pd-page,.pd-cover{padding:48px 56px;border-bottom:1px solid #e5e7eb;page-break-after:always;min-height:100vh}
.pd-cover{display:flex;flex-direction:column;justify-content:center;background:linear-gradient(135deg,#063b1f,#0a5c30);color:#fff}
.pd-cover img{max-height:60px;width:auto;display:block;margin-bottom:20px}
.pd-cover-kicker{letter-spacing:.3em;font-size:11px;opacity:.8}
.pd-cover-title{font-size:42px;font-weight:800;margin:10px 0}
.pd-cover-sub{font-size:16px;opacity:.92}
.pd-cover-meta{display:flex;gap:40px;margin-top:32px;flex-wrap:wrap}
.pd-cover-meta div{display:flex;flex-direction:column}
.pd-cover-meta span{font-size:10px;text-transform:uppercase;letter-spacing:.08em;opacity:.7}
.pd-cover-meta b{font-size:18px}
.pd-cover-foot{margin-top:auto;font-size:10px;opacity:.7}
.pd-h{font-size:20px;font-weight:800;color:#0a5c30;margin-bottom:14px;border-bottom:2px solid #0a5c30;padding-bottom:6px}
.pd-page ul,.pd-page ol{margin:8px 0 8px 20px}
.pd-page li{margin:4px 0}
.pd-end{text-align:center;color:#aaa;font-size:11px;padding:30px}
@media print{.pd-page,.pd-cover{page-break-after:always}}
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