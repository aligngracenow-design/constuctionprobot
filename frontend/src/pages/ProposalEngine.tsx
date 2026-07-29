import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { cn } from "@/lib/utils";
import { Sparkles, FileText, Users, Layers, Send, Check, Loader2, Plus, Pencil, Trash2, X, ArrowLeft, Download, GitCompare, Mail, Eye, RefreshCw } from "lucide-react";

const PROJECT_TYPES = ["New Build", "Occupied Reno", "Design-Build", "TI", "Infrastructure", "Service"];
const STATUSES = ["Qualifying", "Bidding", "Submitted", "Awarded", "Lost"];

/* ═══════════════════════════════════════════════════════════════
   PROPOSAL ENGINE — Pipeline · Templates · Team · Generate
   Full CRUD for bids/projects. Back button. Template management.
   ═══════════════════════════════════════════════════════════════ */
export default function ProposalEngine({ onBack, onBidCompare }: { onBack: () => void; onBidCompare?: () => void }) {
  const [projects, setProjects] = useState<any[]>([]);
  const [templates, setTemplates] = useState<any[]>([]);
  const [team, setTeam] = useState<any[]>([]);
  const [selectedProject, setSelectedProject] = useState("");
  const [selectedTemplates, setSelectedTemplates] = useState<string[]>([]);
  const [generating, setGenerating] = useState(false);
  const [generated, setGenerated] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // ── Edit / New Bid modal state ──
  const [editModal, setEditModal] = useState(false);
  const [editing, setEditing] = useState<any>(null); // null = new, object = edit
  const [saving, setSaving] = useState(false);
  const [editError, setEditError] = useState("");

  // ── Template detail modal ──
  const [templateDetail, setTemplateDetail] = useState<any>(null);

  // ── Send to Client modal state ──
  const [sendModal, setSendModal] = useState(false);
  const [sendEmail, setSendEmail] = useState("");
  const [sendSubject, setSendSubject] = useState("");
  const [sendMessage, setSendMessage] = useState("");
  const [sending, setSending] = useState(false);
  const [sendError, setSendError] = useState("");
  const [refreshing, setRefreshing] = useState(false);
  const [proposalHTML, setProposalHTML] = useState("");

  const fetchData = () => {
    Promise.all([
      fetch("/api/proposals/projects").then(r => r.json()),
      fetch("/api/proposals/templates").then(r => r.json()),
      fetch("/api/proposals/team").then(r => r.json()),
    ]).then(([p, t, tm]) => {
      setProjects(p.projects || []);
      setTemplates(t.templates || []);
      setTeam(tm.team || []);
      setLoading(false);
    }).catch(() => setLoading(false));
  };

  useEffect(() => { fetchData(); }, []);

  const toggleTemplate = (id: string) => {
    setSelectedTemplates(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
    );
  };

  const handleGenerate = async () => {
    if (!selectedProject) return;
    setGenerating(true);
    setGenerated(null);
    try {
      const r = await fetch("/api/proposals/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ project_id: selectedProject, template_ids: selectedTemplates }),
      });
      const d = await r.json();
      setGenerated(d);
      setProposalHTML(buildProposalHTML());
    } catch (e) { /* ignore */ }
    setGenerating(false);
  };

  // ── CRUD operations ──
  const openNewBid = () => {
    setEditing({
      id: "", name: "", client: "", type: "New Build", budget: 0, sqft: 0,
      status: "Qualifying", pct: 0, score: 50, due: "", notes: ""
    });
    setEditError("");
    setEditModal(true);
  };

  const openEdit = (p: any) => {
    setEditing({ ...p });
    setEditError("");
    setEditModal(true);
  };

  const handleSave = async () => {
    if (!editing) return;
    if (!editing.name?.trim()) { setEditError("Project name is required"); return; }
    setSaving(true);
    setEditError("");
    try {
      const isNew = !editing.id;
      const endpoint = isNew ? "/api/proposals/projects/create" : "/api/proposals/projects/update";
      const r = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(editing),
      });
      const d = await r.json();
      if (d.ok) {
        setEditModal(false);
        fetchData();
      } else {
        setEditError(d.error || "Save failed");
      }
    } catch (e) {
      setEditError("Network error");
    }
    setSaving(false);
  };

  const handleDelete = async (id: string) => {
    if (!confirm(`Delete project ${id}? This cannot be undone.`)) return;
    try {
      const r = await fetch("/api/proposals/projects/delete", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id }),
      });
      const d = await r.json();
      if (d.ok) {
        if (selectedProject === id) setSelectedProject("");
        fetchData();
      }
    } catch (e) { /* ignore */ }
  };

  // ── Inline status change from pipeline card ──
  const handleStatusChange = async (id: string, newStatus: string) => {
    try {
      const r = await fetch("/api/proposals/projects/update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id, status: newStatus }),
      });
      const d = await r.json();
      if (d.ok) fetchData();
    } catch (e) { /* ignore */ }
  };

  // ── Refresh all data ──
  const handleRefresh = () => {
    setRefreshing(true);
    fetchData();
    setTimeout(() => setRefreshing(false), 500);
  };

  // ── Full proposal document builder (ported from old GTB proposal-render.js) ──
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
    name: "Green Touch Builders", license: "Class A Contractor — VA, DC, MD",
    phone: "703.996.9178", website: "greentouchbuilders.com",
    services: ["General Contracting", "Pre-Construction", "Design-Build", "Construction Management", "Occupied Renovations", "Repair & Facility Maintenance", "Emergency Response"],
    clients: ["Wells Fargo", "EDENS", "Troon Golf", "VIDA Fitness", "Lauer Commercial", "National Theatre", "District Winery", "Peterson Companies", "UA Companies"],
    sectors: ["Commercial Office", "Financial", "Hospitality", "Fitness", "Restaurant/Brewery", "Mixed-Use/Retail", "Cultural/Historic", "Industrial/Flex"],
  };
  const EXP = [
    { name: "Wells Fargo DC", client: "Wells Fargo", value: "$2.3M", type: "Occupied Reno", year: "2023" },
    { name: "VIDA Fitness + Bang Salon + Aura Spa", client: "UA Companies", value: "$4.1M", type: "Ground-Up", year: "2024" },
    { name: "Capitol City Brewing", client: "Capitol City Brewing Co", value: "$3.5M", type: "Tenant Impr", year: "2024" },
    { name: "Troon Golf Corporate HQ", client: "Troon Golf", value: "$1.2M", type: "Occupied Reno", year: "2023" },
    { name: "EDENS Mixed-Use Portfolio", client: "EDENS", value: "$4.2M", type: "Tenant Impr", year: "2020-24" },
    { name: "Lauer Commercial Portfolio", client: "Lauer CRE", value: "$3.1M", type: "Tenant Impr", year: "2019-24" },
  ];
  const money = (n: number) => `$${n.toFixed(1)}M`;
  const initials = (name: string) => name.split(" ").map(x => x[0]).join("");

  const buildProposalHTML = () => {
    const proj = projects.find(p => p.id === selectedProject) || { name: "Proposal", client: "Client", type: "New Build", budget: 1, sqft: 1000 } as any;
    const full = generated?.preset !== "quick";
    const pages = templates.filter(t => full || t.req);
    const no = generated?.id || `GTB-2026-0${Math.floor(Math.random() * 40) + 53}`;
    const gc = +(proj.budget * 0.09).toFixed(2);
    const total = +(proj.budget + gc).toFixed(2);
    const today = new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
    const totalWeeks = PHASES.reduce((a, ph) => a + ph.wks, 0);
    const tm = team.length ? team : [];

    const letterhead = `<div style="display:flex;align-items:center;gap:16px;margin-bottom:18px"><img src="${window.location.origin}/gtb-logo.jpg" alt="Green Touch Builders" style="width:84px;height:84px;border-radius:12px;object-fit:cover;border:2px solid #fff;box-shadow:0 4px 16px rgba(0,0,0,.25)" onerror="this.style.display='none'"><div><div style="font-weight:800;font-size:16px;color:#fff">Green Touch Builders</div><div style="font-size:11px;opacity:.85">Class A Contractor · VA · DC · MD · 25+ Years</div></div></div>`;

    const pageHTML = (t: any) => {
      switch (t.n) {
        case 1: return `<section class="pd-page"><h2 class="pd-h">Cover</h2><p style="color:#666">See title page.</p></section>`;
        case 2: return `<section class="pd-page"><h2 class="pd-h">Our Team</h2><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">${tm.map(m => `<div style="text-align:center"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;margin:0 auto 6px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#666">${m.role}</div></div>`).join("")}</div></section>`;
        case 3: return `<section class="pd-page"><h2 class="pd-h">Table of Contents</h2><ol style="margin:4px 0 4px 20px">${templates.map(x => `<li>${x.page}</li>`).join("")}</ol></section>`;
        case 4: return `<section class="pd-page"><h2 class="pd-h">Cover Letter</h2>${letterhead}<p>${today}</p><p><b>${proj.client}</b><br>Attn: Project Leadership</p><p>Dear ${proj.client} Team,</p><p>Thank you for the opportunity to present this proposal for <b>${proj.name}</b>. Green Touch Builders is a Class A general contractor serving Virginia, Washington DC, and Maryland, with deep experience in ${proj.type.toLowerCase()} delivery across the commercial, financial, hospitality, and cultural sectors.</p><p>We have assembled a dedicated team led by our ownership and pre-construction leadership, and we have structured this proposal to give you a clear, transparent view of scope, cost, schedule, and the risk controls that protect your investment.</p><p>Respectfully,<br><b>Graham Morris</b><br>President & Owner, Green Touch Builders</p></section>`;
        case 5: return `<section class="pd-page"><h2 class="pd-h">Company Overview</h2><p>${COMPANY.name} is a Class A general contractor (${COMPANY.license}) delivering complex commercial construction across the DMV. We specialize in ${COMPANY.services.join(", ").toLowerCase()}.</p><p>Repeat clients — including ${COMPANY.clients.slice(0, 5).join(", ")} — return to Green Touch because we deliver on time and under budget without surprises.</p><p><b>Differentiators:</b></p><ul><li>Ownership personally oversees every proposal and pre-construction engagement.</li><li>Value engineering averages 12% in documented client savings.</li><li>Real-time project dashboards keep owners informed at every stage.</li><li>Occupied-renovation expertise minimizes disruption to active operations.</li></ul></section>`;
        case 6: return `<section class="pd-page"><h2 class="pd-h">Organizational Chart</h2><div style="display:flex;flex-direction:column;gap:10px;align-items:center"><div style="background:#0a5c30;color:#fff;padding:8px 14px;border-radius:8px;font-weight:600">Graham Morris — President / Owner</div><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">${tm.filter(m => ["Chief Estimator", "Director of Pre-Construction", "General Superintendent"].includes(m.role)).map(m => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">${m.name} — ${m.role}</div>`).join("")}</div><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">${tm.filter(m => !["Chief Estimator", "Director of Pre-Construction", "General Superintendent", "President / Owner"].includes(m.role)).map(m => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">${m.name} — ${m.role}</div>`).join("") || '<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">Project Team</div>'}</div></div></section>`;
        case 7: return `<section class="pd-page"><h2 class="pd-h">Low-Risk Delivery Approach</h2><p>We earn the lowest-risk path to completion through disciplined pre-construction:</p><ul><li><b>Constructability review</b> — identify conflicts and optimize systems during design.</li><li><b>Value engineering</b> — validate every line item against current subcontractor pricing.</li><li><b>Logistics & phasing plan</b> — protect occupied operations and maintain access.</li><li><b>Contingency discipline</b> — a transparent, disclosed contingency, not padded line items.</li></ul></section>`;
        case 8: return `<section class="pd-page"><h2 class="pd-h">Technical Competence</h2><p>Green Touch is fluent across the full CSI MasterFormat spectrum:</p><div style="display:flex;flex-wrap:wrap;gap:6px">${CSI.map(d => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${d.code} · ${d.name}</span>`).join("")}</div></section>`;
        case 9: return `<section class="pd-page"><h2 class="pd-h">Pre-Construction Approach</h2><ol style="margin:6px 0 6px 20px"><li><b>Discovery</b> — understand program, budget targets, and success criteria.</li><li><b>Constructability & Design Coordination</b> — resolve conflicts before pricing.</li><li><b>Estimating & Subcontractor Outreach</b> — market-true CSI budget.</li><li><b>Value Engineering</b> — identify savings without sacrificing intent.</li><li><b>Scheduling & Logistics</b> — CPM schedule and phasing plan.</li><li><b>Proposal & Mobilization</b> — transparent proposal, clean handoff to field.</li></ol></section>`;
        case 10: return `<section class="pd-page"><h2 class="pd-h">Team Bios</h2>${tm.map(m => `<div style="border-top:1px solid #eee;padding:14px 0"><div style="font-size:15px;font-weight:700">${m.name} — ${m.role} <span style="color:#0a5c30;font-size:11px">${m.yrs} yrs</span></div><p style="margin:6px 0">${m.bio || ""}</p><div style="display:flex;flex-wrap:wrap;gap:5px;margin:8px 0">${(m.certs || []).concat(m.spec || []).map((c: string) => `<span style="font-size:10px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:2px 7px;border-radius:10px">${c}</span>`).join("")}</div>${m.cap ? `<p style="font-style:italic;color:#444;margin-top:6px">"${m.cap}"</p>` : ""}</div>`).join("")}</section>`;
        case 11: return `<section class="pd-page"><h2 class="pd-h">Client List</h2><div style="display:flex;flex-wrap:wrap;gap:6px">${COMPANY.clients.map(c => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${c}</span>`).join("")}</div><p style="margin-top:14px">Sectors: ${COMPANY.sectors.join(" · ")}</p></section>`;
        case 12: return `<section class="pd-page"><h2 class="pd-h">Project Experience Portfolio</h2><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">${EXP.map(e => `<div style="border:1px solid #ddd;border-radius:8px;padding:12px"><div style="font-weight:700">${e.name}</div><div style="color:#0a5c30;font-size:12px">${e.client}</div><div style="display:flex;justify-content:space-between;font-size:11px;color:#555;margin-top:6px"><span>${e.type}</span><span>${e.year}</span><span style="font-weight:700;color:#0a5c30">${e.value}</span></div></div>`).join("")}</div></section>`;
        case 13: return `<section class="pd-page"><h2 class="pd-h">References</h2><p>Provided upon request for short-listed clients. Representative past owners include Wells Fargo, EDENS, Troon Golf, UA Companies, and Lauer Commercial.</p></section>`;
        case 14: return `<section class="pd-page"><h2 class="pd-h">Proposal Letter</h2><p>Green Touch Builders hereby proposes to furnish all labor, materials, equipment, and coordination necessary to complete <b>${proj.name}</b> for <b>${proj.client}</b> in accordance with the contract documents, for a total proposed price of <b>${money(total)}</b> (${proj.type} delivery).</p><p>This proposal is valid for 30 days from ${today}. Pricing excludes owner-furnished items, permits, and utility connections unless noted.</p></section>`;
        case 15: { const rows = CSI.map(d => `<tr><td>${d.code}</td><td>${d.name}</td><td style="text-align:right">$${(proj.budget * d.pct).toFixed(1)}M</td><td style="text-align:right">${Math.round(d.pct * 100)}%</td></tr>`).join(""); return `<section class="pd-page"><h2 class="pd-h">Budget / Estimate (CSI)</h2><table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Div</th><th style="text-align:left;padding:7px 10px">Description</th><th style="text-align:right;padding:7px 10px">Amount</th><th style="text-align:right;padding:7px 10px">%</th></tr></thead><tbody>${rows}<tr style="font-weight:700;background:#f3faf5"><td></td><td>Construction Subtotal</td><td style="text-align:right">${money(proj.budget)}</td><td style="text-align:right">100%</td></tr><tr><td>01</td><td>General Conditions (9%)</td><td style="text-align:right">${money(gc)}</td><td style="text-align:right">9%</td></tr><tr style="font-weight:800;background:#eafaf0"><td></td><td><b>Proposal Total</b></td><td style="text-align:right"><b>${money(total)}</b></td><td></td></tr></tbody></table><p style="font-size:10px;color:#888;margin-top:8px;font-style:italic">Estimate based on current market conditions and Green Touch cost database. Final pricing confirmed at subcontractor buy-out.</p></section>`; }
        case 16: { let wk = 0; const srows = PHASES.map(ph => { const s = wk + 1; wk += ph.wks; return `<tr><td>${ph.name}</td><td style="text-align:right">Wk ${s}–${wk}</td><td style="text-align:right">${ph.wks} wks</td></tr>`; }).join(""); return `<section class="pd-page"><h2 class="pd-h">Project Schedule</h2><table style="width:100%;border-collapse:collapse;margin:10px 0;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Phase</th><th style="text-align:right;padding:7px 10px">Window</th><th style="text-align:right;padding:7px 10px">Duration</th></tr></thead><tbody>${srows}<tr style="font-weight:800;background:#eafaf0"><td><b>Total</b></td><td></td><td style="text-align:right"><b>${totalWeeks} wks</b></td></tr></tbody></table></section>`; }
        case 17: return `<section class="pd-page"><h2 class="pd-h">General Conditions</h2><ul><li>Project meetings weekly; minutes distributed to owner.</li><li>Subcontractor default insurance, bonds, and licensing verified prior to mobilization.</li><li>RFIs responded to within 2 business days.</li><li>Daily reports and photo documentation uploaded to owner dashboard.</li><li>Quality control inspections at each milestone.</li><li>Safety program per OSHA 30-Hour and site-specific plan.</li><li>Change orders documented, priced, and approved before execution.</li></ul></section>`;
        case 18: return `<section class="pd-page"><h2 class="pd-h">Contract Summary</h2><table style="width:100%;border-collapse:collapse;font-size:12px"><tbody><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Contractor</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${COMPANY.name}</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">License</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${COMPANY.license}</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Project</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${proj.name}</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Client</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${proj.client}</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Delivery Method</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${proj.type}</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Proposed Price</td><td style="padding:7px 10px;border-bottom:1px solid #eee"><b>${money(total)}</b></td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Term</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${totalWeeks} weeks est.</td></tr><tr><td style="padding:7px 10px">Payment Terms</td><td style="padding:7px 10px">Monthly AIA G702/703, net 30</td></tr></tbody></table></section>`;
        case 19: return `<section class="pd-page"><h2 class="pd-h">Qualified Subcontractors</h2><p>Trade partners are pre-vetted for license, insurance, and performance history:</p><div style="display:flex;flex-wrap:wrap;gap:6px">${["Concrete", "Steel / Metals", "Carpentry", "Roofing & Waterproofing", "Glazing", "Drywall & Finishes", "Plumbing", "HVAC", "Electrical", "Fire Protection", "Security", "Low Voltage"].map(s => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${s}</span>`).join("")}</div></section>`;
        case 20: return `<section class="pd-page"><h2 class="pd-h">Certificate of Insurance</h2><table style="width:100%;border-collapse:collapse;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Coverage</th><th style="text-align:right;padding:7px 10px">Limit</th></tr></thead><tbody><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Commercial General Liability</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">$2,000,000 / $4,000,000</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Automobile Liability</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">$1,000,000</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Workers Compensation</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">Statutory</td></tr><tr><td style="padding:7px 10px">Umbrella / Excess</td><td style="text-align:right;padding:7px 10px">$5,000,000</td></tr></tbody></table><p style="font-size:10px;color:#888;margin-top:8px;font-style:italic">Certificates issued naming ${proj.client} as additional insured upon award.</p></section>`;
        case 21: return `<section class="pd-page"><h2 class="pd-h">Acceptance & Signature</h2><p>By signing below, ${proj.client} accepts Proposal ${no} for ${money(total)} and authorizes Green Touch Builders to proceed per the contract documents.</p><div style="display:flex;gap:30px;margin-top:40px;flex-wrap:wrap"><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>Client — Authorized Signature</div></div><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>Date</div></div><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>Green Touch Builders — Graham Morris</div></div></div></section>`;
        default: return `<section class="pd-page"><h2 class="pd-h">${t.page}</h2></section>`;
      }
    };

    const sections = pages.map(t => pageHTML(t)).join("\n");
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
  <img src="${window.location.origin}/gtb-logo.jpg" alt="Green Touch Builders" onerror="this.style.display='none'">
  <div class="pd-cover-kicker">CONSTRUCTION PROPOSAL</div>
  <h1 class="pd-cover-title">${proj.name}</h1>
  <div class="pd-cover-sub">Prepared exclusively for <b>${proj.client}</b></div>
  <div class="pd-cover-meta">
    <div><span>Proposal No.</span><b>${no}</b></div>
    <div><span>Date</span><b>${today}</b></div>
    <div><span>Project Value</span><b>${money(total)}</b></div>
    <div><span>Delivery</span><b>${proj.type}</b></div>
  </div>
  <div class="pd-cover-foot">Green Touch Builders · Class A Contractor (VA · DC · MD) · 703.996.9178 · greentouchbuilders.com</div>
</div>
${sections}
<div class="pd-end">— End of Proposal ${no} —</div>
</body></html>`;
  };

  // ── Open print-to-PDF window ──
  const handlePrintPDF = () => {
    const html = buildProposalHTML();
    const w = window.open("", "_blank");
    if (!w) { alert("Pop-up blocked. Allow pop-ups to download the PDF."); return; }
    w.document.write(html);
    w.document.close();
    setTimeout(() => w.print(), 400);
  };

  // ── Download proposal as HTML file ──
  const handleDownload = () => {
    const html = buildProposalHTML();
    const blob = new Blob([html], { type: "text/html" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `proposal_${(projects.find(p => p.id === selectedProject)?.name || "proposal").replace(/\s+/g, "_").toLowerCase()}.html`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  // ── Open Send to Client modal ──
  const openSendModal = () => {
    const proj = projects.find(p => p.id === selectedProject) || {};
    const projectName = proj.name || generated?.project || "Proposal";
    setSendEmail(proj.client ? `${proj.client.toLowerCase().replace(/\s+/g, ".")}@example.com` : "");
    setSendSubject(`Proposal for ${projectName}`);
    setSendMessage(
      `Hello,\n\nPlease find attached our proposal for ${projectName}.\n\nThis proposal includes ${generated?.templates_used || 0} template sections covering the full project scope.\n\nWe look forward to discussing this with you.\n\nBest regards,\nThe ProBot Team`
    );
    setSendError("");
    setSendModal(true);
  };

  // ── Send proposal to client (POST /api/proposals/send) ──
  const handleSend = async () => {
    if (!sendEmail.trim()) { setSendError("Client email is required"); return; }
    setSending(true);
    setSendError("");
    try {
      const r = await fetch("/api/proposals/send", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          proposal_id: generated?.id,
          to: sendEmail,
          subject: sendSubject,
          message: sendMessage,
        }),
      });
      if (r.status === 404) {
        console.log("[proposals/send] Endpoint not implemented yet (404). Email would have been sent to:", sendEmail);
        setSendModal(false);
        alert("Email endpoint not yet available. Your message was logged — endpoint /api/proposals/send returned 404.");
      } else if (r.ok) {
        const d = await r.json();
        console.log("[proposals/send] Sent:", d);
        setSendModal(false);
      } else {
        setSendError("Failed to send. Server returned " + r.status);
      }
    } catch (e: any) {
      console.log("[proposals/send] Network error:", e);
      setSendError("Network error — please try again.");
    }
    setSending(false);
  };

  const getStatusColor = (s: string) => {
    switch (s) {
      case "Qualifying": return "bg-blue-500/10 text-blue-400 border-blue-500/30";
      case "Bidding": return "bg-amber-500/10 text-amber-400 border-amber-500/30";
      case "Submitted": return "bg-indigo-500/10 text-indigo-400 border-indigo-500/30";
      case "Awarded": return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
      case "Lost": return "bg-red-500/10 text-red-400 border-red-500/30";
      default: return "bg-zinc-500/10 text-zinc-400 border-zinc-500/30";
    }
  };

  const formatBudget = (b: number) => {
    if (!b || b === 0) return "$0";
    return b >= 1 ? `$${b.toFixed(1)}M` : `$${(b * 1000).toFixed(0)}K`;
  };

  if (loading) return (
    <div className="flex items-center justify-center min-h-[60vh]">
      <Loader2 className="w-8 h-8 animate-spin text-emerald-400" />
    </div>
  );

  return (
    <div className="max-w-5xl mx-auto px-4 py-8">
      {/* ── Header with back button ── */}
      <div className="flex items-center gap-3 mb-6">
        <Button variant="ghost" size="icon" onClick={onBack} className="text-muted-foreground hover:text-white shrink-0">
          <ArrowLeft className="w-5 h-5" />
        </Button>
        <Sparkles className="w-8 h-8 text-emerald-400" />
        <div className="flex-1">
          <h1 className="text-3xl font-bold gradient-text">Proposal Engine</h1>
          <p className="text-sm text-muted-foreground">Build winning proposals from your project pipeline. Create bids, select templates, generate downloadable proposals, and compare subcontractor bids.</p>
        </div>
        <Button variant="ghost" size="icon" onClick={handleRefresh} className="text-muted-foreground hover:text-white shrink-0" title="Refresh all data">
          <RefreshCw className={cn("w-5 h-5", refreshing && "animate-spin")} />
        </Button>
        <Button onClick={openNewBid} className="bg-emerald-600 hover:bg-emerald-500 text-white">
          <Plus className="w-4 h-4 mr-1" /> New Bid
        </Button>
      </div>

      {/* ── Edit/New Bid Modal ── */}
      {editModal && editing && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setEditModal(false)}>
          <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-6 w-full max-w-lg mx-4 shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold">{editing.id ? `Edit ${editing.name}` : "New Bid"}</h2>
              <Button variant="ghost" size="icon" onClick={() => setEditModal(false)}>
                <X className="w-4 h-4" />
              </Button>
            </div>
            {editError && <div className="mb-4 p-2 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">{editError}</div>}
            <div className="space-y-3 max-h-[60vh] overflow-y-auto">
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Project Name *</label>
                <Input value={editing.name || ""} onChange={e => setEditing({...editing, name: e.target.value})}
                  placeholder="Project name" className="bg-zinc-800 border-zinc-700" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">Client</label>
                  <Input value={editing.client || ""} onChange={e => setEditing({...editing, client: e.target.value})}
                    placeholder="Client name" className="bg-zinc-800 border-zinc-700" />
                </div>
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">Type</label>
                  <select value={editing.type || "New Build"} onChange={e => setEditing({...editing, type: e.target.value})}
                    className="w-full h-10 rounded-lg border border-zinc-700 bg-zinc-800 px-3 text-sm text-zinc-100">
                    {PROJECT_TYPES.map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">Budget ($M)</label>
                  <Input type="number" step="0.1" value={editing.budget || 0}
                    onChange={e => setEditing({...editing, budget: parseFloat(e.target.value) || 0})}
                    className="bg-zinc-800 border-zinc-700" />
                </div>
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">SQFT</label>
                  <Input type="number" value={editing.sqft || 0}
                    onChange={e => setEditing({...editing, sqft: parseInt(e.target.value) || 0})}
                    className="bg-zinc-800 border-zinc-700" />
                </div>
              </div>
              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">Status</label>
                  <select value={editing.status || "Qualifying"} onChange={e => setEditing({...editing, status: e.target.value})}
                    className="w-full h-10 rounded-lg border border-zinc-700 bg-zinc-800 px-3 text-sm text-zinc-100">
                    {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
                  </select>
                </div>
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">Score</label>
                  <Input type="number" value={editing.score || 50}
                    onChange={e => setEditing({...editing, score: parseInt(e.target.value) || 0})}
                    className="bg-zinc-800 border-zinc-700" />
                </div>
                <div>
                  <label className="text-xs text-zinc-400 mb-1 block">Due Date</label>
                  <Input value={editing.due || ""} onChange={e => setEditing({...editing, due: e.target.value})}
                    placeholder="Aug 15" className="bg-zinc-800 border-zinc-700" />
                </div>
              </div>
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Notes</label>
                <Input value={editing.notes || ""} onChange={e => setEditing({...editing, notes: e.target.value})}
                  placeholder="Any notes about this bid..." className="bg-zinc-800 border-zinc-700" />
              </div>
            </div>
            <div className="flex gap-2 mt-6">
              <Button onClick={handleSave} disabled={saving} className="bg-emerald-600 hover:bg-emerald-500 flex-1">
                {saving ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Check className="w-4 h-4 mr-1" />}
                {editing.id ? "Save Changes" : "Create Bid"}
              </Button>
              <Button variant="outline" onClick={() => setEditModal(false)} className="border-zinc-700">Cancel</Button>
            </div>
          </div>
        </div>
      )}

      {/* ── Send to Client Modal ── */}
      {sendModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setSendModal(false)}>
          <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-6 w-full max-w-md mx-4 shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold flex items-center gap-2"><Mail className="w-5 h-5 text-emerald-400" /> Send to Client</h2>
              <Button variant="ghost" size="icon" onClick={() => setSendModal(false)}>
                <X className="w-4 h-4" />
              </Button>
            </div>
            {sendError && <div className="mb-4 p-2 bg-red-500/10 border border-red-500/30 rounded text-red-400 text-sm">{sendError}</div>}
            <div className="space-y-3">
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Client Email *</label>
                <Input value={sendEmail} onChange={e => setSendEmail(e.target.value)}
                  placeholder="client@example.com" className="bg-zinc-800 border-zinc-700" />
              </div>
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Subject</label>
                <Input value={sendSubject} onChange={e => setSendSubject(e.target.value)}
                  placeholder="Email subject" className="bg-zinc-800 border-zinc-700" />
              </div>
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Message</label>
                <Textarea value={sendMessage} onChange={e => setSendMessage(e.target.value)}
                  placeholder="Email message body..." rows={6} className="bg-zinc-800 border-zinc-700 resize-y" />
              </div>
            </div>
            <div className="flex gap-2 mt-6">
              <Button onClick={handleSend} disabled={sending} className="bg-emerald-600 hover:bg-emerald-500 flex-1">
                {sending ? <Loader2 className="w-4 h-4 mr-1 animate-spin" /> : <Send className="w-4 h-4 mr-1" />}
                Send
              </Button>
              <Button variant="outline" onClick={() => setSendModal(false)} className="border-zinc-700">Cancel</Button>
            </div>
          </div>
        </div>
      )}

      {/* ── Template Detail Modal ── */}
      {templateDetail && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setTemplateDetail(null)}>
          <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-6 w-full max-w-md mx-4" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold">#{templateDetail.n} {templateDetail.page}</h2>
              <Button variant="ghost" size="icon" onClick={() => setTemplateDetail(null)}>
                <X className="w-4 h-4" />
              </Button>
            </div>
            <div className="space-y-2 text-sm">
              {templateDetail.cat && <p><span className="text-zinc-500">Category:</span> {templateDetail.cat}</p>}
              {templateDetail.req && <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30">Required</Badge>}
              {templateDetail.desc && <p className="text-zinc-400">{templateDetail.desc}</p>}
              {!templateDetail.desc && !templateDetail.cat && <p className="text-zinc-500">Template ready for use in proposal generation.</p>}
            </div>
            <Button variant="outline" className="mt-4 w-full border-zinc-700"
              onClick={() => { toggleTemplate(templateDetail.page); setTemplateDetail(null); }}>
              {selectedTemplates.includes(templateDetail.page) ? "Deselect" : "Add to Selection"}
            </Button>
          </div>
        </div>
      )}

      <Tabs defaultValue="pipeline">
        <TabsList variant="line" className="mb-8">
          <TabsTrigger value="pipeline"><Layers className="w-4 h-4 mr-1" />Pipeline ({projects.length})</TabsTrigger>
          <TabsTrigger value="templates"><FileText className="w-4 h-4 mr-1" />Templates ({templates.length})</TabsTrigger>
          <TabsTrigger value="team"><Users className="w-4 h-4 mr-1" />Team ({team.length})</TabsTrigger>
          <TabsTrigger value="generate"><Send className="w-4 h-4 mr-1" />Generate</TabsTrigger>
        </TabsList>

        {/* ─── Pipeline Tab ─── */}
        <TabsContent value="pipeline">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-medium text-muted-foreground">Project Pipeline</h2>
            {onBidCompare && (
              <Button size="sm" variant="outline" onClick={onBidCompare} className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10">
                <GitCompare className="w-4 h-4 mr-1" /> Compare Bids
              </Button>
            )}
          </div>
          <div className="grid gap-3">
            {projects.map((p) => (
              <Card key={p.id} className={cn("glass hover:border-emerald-500/30 transition-colors", selectedProject === p.id && "border-emerald-500/50")}>
                <CardContent className="p-4 flex items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-semibold truncate">{p.name}</span>
                      <Badge className={cn("text-[10px]", getStatusColor(p.status))}>{p.status}</Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">{p.client || "—"} · {p.type}</p>
                    {p.notes && <p className="text-xs text-zinc-500 mt-0.5 truncate">{p.notes}</p>}
                  </div>
                  <div className="text-right shrink-0">
                    <div className="font-mono font-bold">{formatBudget(p.budget)}</div>
                    <div className="flex items-center gap-2 mt-1 text-xs text-muted-foreground">
                      <span>Score: {p.score}</span>
                      <span>Due: {p.due || "—"}</span>
                    </div>
                  </div>
                  <div className="flex gap-1 shrink-0 items-center">
                    <select
                      value={p.status}
                      onChange={(e) => handleStatusChange(p.id, e.target.value)}
                      className="h-8 rounded-lg border border-zinc-700 bg-zinc-800 px-2 text-xs text-zinc-200 hover:border-emerald-500/50 cursor-pointer"
                      title="Change status"
                    >
                      {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
                    </select>
                    <Button size="sm" variant="outline" className="text-xs border-zinc-700" onClick={() => { setSelectedProject(p.id); setSelectedTemplates([]); setGenerated(null); }}>
                      Select
                    </Button>
                    <Button size="sm" variant="ghost" className="text-xs text-zinc-400 hover:text-white" onClick={() => openEdit(p)}>
                      <Pencil className="w-3.5 h-3.5" />
                    </Button>
                    <Button size="sm" variant="ghost" className="text-xs text-zinc-500 hover:text-red-400" onClick={() => handleDelete(p.id)}>
                      <Trash2 className="w-3.5 h-3.5" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
            {!projects.length && (
              <div className="text-center py-12">
                <p className="text-sm text-muted-foreground mb-3">No bids in pipeline yet.</p>
                <Button onClick={openNewBid} variant="outline" className="border-emerald-500/30 text-emerald-400">
                  <Plus className="w-4 h-4 mr-1" /> Create Your First Bid
                </Button>
              </div>
            )}
          </div>
          {selectedProject && (
            <p className="text-xs text-emerald-400 mt-3">Selected: {projects.find(p => p.id === selectedProject)?.name}</p>
          )}
        </TabsContent>

        {/* ─── Templates Tab ─── */}
        <TabsContent value="templates">
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-2">
            {templates.map((t) => {
              const isSel = selectedTemplates.includes(t.page) || selectedTemplates.includes(String(t.n));
              return (
                <button
                  key={t.n}
                  onClick={() => setTemplateDetail(t)}
                  className={cn(
                    "text-left p-3 rounded-lg border transition-all text-sm",
                    isSel ? "border-emerald-500 bg-emerald-500/10 text-emerald-300" : "border-zinc-800 bg-zinc-900/50 hover:border-zinc-700 text-zinc-300"
                  )}
                >
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs text-emerald-400">#{t.n}</span>
                    <span className="font-medium">{t.page}</span>
                    {t.req && <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 text-[10px]">Required</Badge>}
                  </div>
                  {t.cat && <div className="text-[10px] text-muted-foreground mt-0.5 ml-7">{t.cat}</div>}
                  {isSel && <div className="text-[10px] text-emerald-400 mt-0.5 ml-7">✓ Selected</div>}
                </button>
              );
            })}
          </div>
          {!templates.length && <p className="text-sm text-muted-foreground text-center py-8">No templates loaded.</p>}
          <p className="text-xs text-zinc-600 mt-3 text-center">Click a template to see details. Selected templates are used in Generate.</p>
        </TabsContent>

        {/* ─── Team Tab ─── */}
        <TabsContent value="team">
          <div className="grid sm:grid-cols-2 gap-3">
            {team.map((m, i) => (
              <Card key={i} className="glass">
                <CardContent className="p-4">
                  <div className="flex items-start gap-3">
                    <div className="w-10 h-10 rounded-full bg-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-sm shrink-0">
                      {m.name?.charAt(0)}
                    </div>
                    <div className="min-w-0">
                      <div className="font-semibold text-sm">{m.name}</div>
                      <div className="text-xs text-emerald-400">{m.role}</div>
                      <div className="text-xs text-muted-foreground mt-1">{m.yrs} yrs · {m.edu}</div>
                      {m.certs?.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-2">
                          {m.certs.slice(0, 3).map((c: string, j: number) => (
                            <Badge key={j} variant="outline" className="text-[10px] border-zinc-700">{c}</Badge>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
          {!team.length && <p className="text-sm text-muted-foreground text-center py-8">No team members loaded.</p>}
        </TabsContent>

        {/* ─── Generate Tab ─── */}
        <TabsContent value="generate">
          <Card className="glass">
            <CardHeader>
              <CardTitle>Generate Proposal</CardTitle>
              <CardDescription>Select a project and templates, then generate your proposal package.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div>
                <label className="text-sm font-medium mb-2 block">Project</label>
                <select
                  value={selectedProject}
                  onChange={(e) => { setSelectedProject(e.target.value); setGenerated(null); }}
                  className="w-full h-10 rounded-lg border border-zinc-800 bg-zinc-900/50 px-3 text-sm focus:border-emerald-500/50 outline-none text-zinc-100"
                >
                  <option value="">Select a project...</option>
                  {projects.map((p) => (
                    <option key={p.id} value={p.id}>{p.name} — {formatBudget(p.budget)}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="text-sm font-medium mb-2 block">Templates ({selectedTemplates.length} selected)</label>
                <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-1.5 max-h-48 overflow-y-auto p-1">
                  {templates.map((t) => {
                    const isSel = selectedTemplates.includes(t.page);
                    return (
                      <button
                        key={t.n}
                        onClick={() => toggleTemplate(t.page)}
                        className={cn(
                          "text-left px-2 py-1.5 rounded text-xs border transition-all",
                          isSel ? "border-emerald-500 bg-emerald-500/10 text-emerald-300" : "border-zinc-800 bg-zinc-900/50 text-zinc-400 hover:border-zinc-700"
                        )}
                      >
                        #{t.n} {t.page}
                      </button>
                    );
                  })}
                </div>
              </div>
              <Button
                onClick={handleGenerate}
                disabled={!selectedProject || generating}
                className="bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950 font-semibold"
                size="lg"
              >
                {generating ? <><Loader2 className="w-4 h-4 mr-2 animate-spin" /> Generating...</> : <><Send className="w-4 h-4 mr-2" /> Generate Proposal</>}
              </Button>
              {generated?.ok && (
                <div className="border border-emerald-500/30 bg-emerald-500/5 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Check className="w-5 h-5 text-emerald-400" />
                    <span className="font-semibold text-emerald-400">Proposal Generated</span>
                  </div>
                  <div className="text-sm space-y-1 text-muted-foreground">
                    <p><span className="font-medium text-foreground">Project:</span> {generated.project}</p>
                    <p><span className="font-medium text-foreground">Templates:</span> {generated.templates_used} pages</p>
                    <div className="flex flex-wrap gap-1 mt-2">
                      {generated.template_names?.map((n: string) => (
                        <Badge key={n} variant="outline" className="text-[10px] border-emerald-500/30 text-emerald-400">{n}</Badge>
                      ))}
                    </div>
                    <p className="text-xs mt-2 font-mono text-emerald-400/70">ID: {generated.id}</p>
                  </div>
                  <div className="flex flex-wrap gap-2 mt-4">
                    <Button onClick={handleDownload} variant="outline" size="sm" className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10">
                      <Download className="w-4 h-4 mr-1" /> Download HTML
                    </Button>
                    <Button onClick={handlePrintPDF} variant="outline" size="sm" className="border-blue-500/30 text-blue-400 hover:bg-blue-500/10">
                      <FileText className="w-4 h-4 mr-1" /> Download PDF
                    </Button>
                    <Button onClick={openSendModal} variant="outline" size="sm" className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10">
                      <Mail className="w-4 h-4 mr-1" /> Send to Client
                    </Button>
                  </div>
                </div>
              )}
              {proposalHTML && (
                <div className="mt-6">
                  <div className="flex items-center gap-2 mb-3">
                    <Eye className="w-4 h-4 text-emerald-400" />
                    <span className="text-sm font-semibold text-emerald-400">Document Preview</span>
                    <span className="text-xs text-zinc-500">(scrollable preview)</span>
                  </div>
                  <div className="bg-white rounded-lg shadow-2xl overflow-y-auto max-h-[70vh] border border-zinc-300 p-4" dangerouslySetInnerHTML={{__html: proposalHTML}} />
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}