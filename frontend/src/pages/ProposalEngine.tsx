import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { cn } from "@/lib/utils";
import { Sparkles, FileText, Users, Layers, Send, Check, Loader2, Plus, Pencil, Trash2, X, ArrowLeft, Download, GitCompare, Mail, Eye, RefreshCw, Crown, GripVertical } from "lucide-react";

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
  const [editing, setEditing] = useState<any>(null);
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

  // ── Template editing state ──
  const [editTplModal, setEditTplModal] = useState(false);
  const [editingTemplate, setEditingTemplate] = useState<any>(null);
  const [templatesOrder, setTemplatesOrder] = useState<string[]>([]); // template page names in display order

  // ── Team assignment state ──
  const [teamAssignModal, setTeamAssignModal] = useState(false);
  const [projectTeamAssign, setProjectTeamAssign] = useState<Record<string, {memberIds: string[]; pocId: string | null}>>({});
  const [assigningPoc, setAssigningPoc] = useState<string | null>(null);

  // ── Editable preview state ──
  const [editedHTML, setEditedHTML] = useState("");
  const [previewRef, setPreviewRef] = useState<HTMLDivElement | null>(null);

  // ── Preset for quick/full ──
  const [preset, setPreset] = useState<string>("full");

  const fetchData = () => {
    Promise.all([
      fetch("/api/proposals/projects").then(r => r.json()),
      fetch("/api/proposals/templates").then(r => r.json()),
      fetch("/api/proposals/team").then(r => r.json()),
    ]).then(([p, t, tm]) => {
      setProjects(p.projects || []);
      setTemplates(t.templates || []);
      setTemplatesOrder((t.templates || []).map((x: any) => x.page));
      setTeam(tm.team || []);
      setLoading(false);
    }).catch(() => setLoading(false));
  };

  useEffect(() => { fetchData(); }, []);

  // ── Load saved draft from localStorage ──
  useEffect(() => {
    if (!generated?.ok) return;
    const proj = projects.find(p => p.id === selectedProject);
    if (!proj) return;
    const key = `gtb_proposal_draft_${selectedProject}`;
    const saved = localStorage.getItem(key);
    if (saved) {
      setEditedHTML(saved);
    }
  }, [generated, selectedProject, projects]);

  const toggleTemplate = (id: string) => {
    setSelectedTemplates(prev =>
      prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]
    );
  };

  const handleGenerate = async (overridePreset?: string) => {
    if (!selectedProject) return;
    setGenerating(true);
    setGenerated(null);
    setProposalHTML("");
    setEditedHTML("");
    const p = overridePreset || "full";
    const isQuick = p === "quick";
    try {
      const endpoint = isQuick ? "/api/proposals/quick-bid" : "/api/proposals/generate";
      const body = isQuick
        ? JSON.stringify({ project_id: selectedProject })
        : JSON.stringify({ project_id: selectedProject, template_ids: selectedTemplates, preset: p });
      const r = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body,
      });
      const d = await r.json();
      if (d.ok) d.preset = p;
      setGenerated(d);
      const html = buildProposalHTML(d, p);
      setProposalHTML(html);
      setEditedHTML(html);
    } catch (e) { console.error("[ProposalEngine] Generate error:", e); }
    setGenerating(false);
  };

  // ── GTB logo — inline SVG as data URI (no btoa, just URL-encode the SVG) ──
  const GTB_LOGO_SVG = 'data:image/svg+xml,' + encodeURIComponent(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 84 84" width="84" height="84">' +
    '<defs><linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">' +
    '<stop offset="0%" stop-color="#084e26"/><stop offset="100%" stop-color="#0a5c30"/>' +
    '</linearGradient></defs>' +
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
    '</svg>'
  );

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

  // ── Template editing helpers ──
  const openEditTpl = (tpl: any) => {
    setEditingTemplate({ ...tpl });
    setEditTplModal(true);
  };

  const handleSaveTemplate = () => {
    if (!editingTemplate) return;
    setTemplates(prev => prev.map(t => t.n === editingTemplate.n ? { ...editingTemplate } : t));
    setEditTplModal(false);
    setEditingTemplate(null);
  };

  const moveTemplate = (idx: number, dir: -1 | 1) => {
    const newOrder = [...templatesOrder];
    const target = idx + dir;
    if (target < 0 || target >= newOrder.length) return;
    [newOrder[idx], newOrder[target]] = [newOrder[target], newOrder[idx]];
    setTemplatesOrder(newOrder);
  };

  const toggleTemplateEnabled = (tpl: any) => {
    setTemplates(prev => prev.map(t => t.n === tpl.n ? { ...t, disabled: !t.disabled } : t));
  };

  // ── Team assignment helpers ──
  const openTeamAssign = () => {
    setTeamAssignModal(true);
  };

  const toggleTeamMember = (memberId: string) => {
    const current = projectTeamAssign[selectedProject] || { memberIds: [], pocId: null };
    const exists = current.memberIds.includes(memberId);
    const updated = {
      ...current,
      memberIds: exists
        ? current.memberIds.filter(id => id !== memberId)
        : [...current.memberIds, memberId],
      pocId: exists && current.pocId === memberId ? null : current.pocId,
    };
    setProjectTeamAssign(prev => ({ ...prev, [selectedProject]: updated }));
  };

  const setPoc = (memberId: string) => {
    const current = projectTeamAssign[selectedProject] || { memberIds: [], pocId: null };
    setProjectTeamAssign(prev => ({
      ...prev,
      [selectedProject]: { ...current, pocId: memberId }
    }));
  };

  const assignedTeamForProject = () => {
    const assign = projectTeamAssign[selectedProject];
    if (!assign) return team;
    return team.filter(m => assign.memberIds.includes(m.name));
  };

  // ── Team hierarchy levels ──
  const teamHierarchy = (member: any) => {
    if (member.role?.toLowerCase().includes("president") || member.role?.toLowerCase().includes("owner")) return "President";
    if (member.role?.toLowerCase().includes("director") || member.role?.toLowerCase().includes("chief") || member.role?.toLowerCase().includes("general super")) return "Director";
    if (member.role?.toLowerCase().includes("manager") || member.role?.toLowerCase().includes("partner") || member.role?.toLowerCase().includes("estimator")) return "PM";
    if (member.role?.toLowerCase().includes("superintendent") || member.role?.toLowerCase().includes("super")) return "Super";
    return "Other";
  };

  const hierarchyOrder = ["President", "Director", "PM", "Super", "Other"];

  // ── Full proposal document builder ──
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

  const buildProposalHTML = (overrideGenerated?: any, overridePreset?: string) => {
    const proj = projects.find(p => p.id === selectedProject) || { name: "Proposal", client: "Client", type: "New Build", budget: 1, sqft: 1000 } as any;
    const gen = overrideGenerated || generated || {};
    const pset = overridePreset || gen?.preset || "full";
    const full = pset !== "quick";

    // For quick bid: only Cover, Budget, Signature (n=1, n=15, n=21)
    const quickPages = [1, 15, 21];
    let pages: any[];
    if (!full) {
      pages = templates.filter(t => quickPages.includes(t.n) || t.req);
    } else {
      pages = templates.filter(t => !t.disabled);
    }

    const no = gen?.id || `GTB-2026-0${Math.floor(Math.random() * 40) + 53}`;
    const gc = +(proj.budget * 0.09).toFixed(2);
    const total = +(proj.budget + gc).toFixed(2);
    const today = new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
    const totalWeeks = PHASES.reduce((a, ph) => a + ph.wks, 0);

    // Use assigned team if available, else all team members
    const assign = projectTeamAssign[selectedProject];
    const tm = assign?.memberIds?.length
      ? team.filter(m => assign.memberIds.includes(m.name))
      : team;

    const pocMember = assign?.pocId ? team.find(m => m.name === assign.pocId) : null;
    const pocInitials = pocMember ? initials(pocMember.name) : "GT";
    const pocName = pocMember?.name || "Graham Morris";

    const logoHtml = `<img src="${GTB_LOGO_SVG}" alt="Green Touch Builders" style="width:84px;height:84px;border-radius:12px;object-fit:cover;border:2px solid #fff;box-shadow:0 4px 16px rgba(0,0,0,.25)">`;

    const letterhead = `<div style="display:flex;align-items:center;gap:16px;margin-bottom:18px">${logoHtml}<div><div style="font-weight:800;font-size:16px;color:#fff">Green Touch Builders</div><div style="font-size:11px;opacity:.85">Class A Contractor · VA · DC · MD · 25+ Years</div></div></div>`;

    const coverLogoHtml = `<img src="${GTB_LOGO_SVG}" alt="Green Touch Builders" style="max-height:60px;width:auto;display:block;margin-bottom:20px">`;

    const pageHTML = (t: any) => {
      switch (t.n) {
        case 1: return `<section class="pd-page"><h2 class="pd-h">Cover</h2><p style="color:#666">See title page.</p></section>`;
        case 2: return `<section class="pd-page"><h2 class="pd-h">Our Team</h2><div style="display:grid;grid-template-columns:repeat(3,1fr);gap:14px">${tm.map(m => `<div style="text-align:center"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:800;margin:0 auto 6px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#666">${m.role}</div></div>`).join("")}</div></section>`;
        case 3: return `<section class="pd-page"><h2 class="pd-h">Table of Contents</h2><ol style="margin:4px 0 4px 20px">${pages.map(x => `<li>${x.page}</li>`).join("")}</ol></section>`;
        case 4: return `<section class="pd-page"><h2 class="pd-h">Cover Letter</h2>${letterhead}<p>${today}</p><p><b>${proj.client}</b><br>Attn: Project Leadership</p><p>Dear ${proj.client} Team,</p><p>Thank you for the opportunity to present this proposal for <b>${proj.name}</b>. Green Touch Builders is a Class A general contractor serving Virginia, Washington DC, and Maryland, with deep experience in ${(proj.type || "construction").toLowerCase()} delivery across the commercial, financial, hospitality, and cultural sectors.</p><p>We have assembled a dedicated team led by our ownership and pre-construction leadership, and we have structured this proposal to give you a clear, transparent view of scope, cost, schedule, and the risk controls that protect your investment.</p><p>Respectfully,<br><b>${pocName}</b><br>${pocMember?.role || "President & Owner"}, Green Touch Builders</p></section>`;
        case 5: return `<section class="pd-page"><h2 class="pd-h">Company Overview</h2><p>${COMPANY.name} is a Class A general contractor (${COMPANY.license}) delivering complex commercial construction across the DMV. We specialize in ${COMPANY.services.join(", ").toLowerCase()}.</p><p>Repeat clients — including ${COMPANY.clients.slice(0, 5).join(", ")} — return to Green Touch because we deliver on time and under budget without surprises.</p><p><b>Differentiators:</b></p><ul><li>Ownership personally oversees every proposal and pre-construction engagement.</li><li>Value engineering averages 12% in documented client savings.</li><li>Real-time project dashboards keep owners informed at every stage.</li><li>Occupied-renovation expertise minimizes disruption to active operations.</li></ul></section>`;
        case 6: return `<section class="pd-page"><h2 class="pd-h">Organizational Chart</h2><div style="display:flex;flex-direction:column;gap:10px;align-items:center"><div style="background:#0a5c30;color:#fff;padding:8px 14px;border-radius:8px;font-weight:600">${pocName} — ${pocMember?.role || "President / Owner"}</div><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">${tm.filter(m => ["Chief Estimator", "Director of Pre-Construction", "General Superintendent"].includes(m.role)).map(m => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">${m.name} — ${m.role}</div>`).join("")}</div><div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center">${tm.filter(m => !["Chief Estimator", "Director of Pre-Construction", "General Superintendent", "President / Owner"].includes(m.role)).map(m => `<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">${m.name} — ${m.role}</div>`).join("") || '<div style="background:#eafaf0;border:1px solid #bfe9cf;color:#0a5c30;padding:8px 14px;border-radius:8px;font-weight:600;font-size:12px">Project Team</div>'}</div></div></section>`;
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
        case 18:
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
            ["Valid Until", new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })],
          ];
          return `<section class="pd-page"><h2 class="pd-h">Contract Summary</h2><table style="width:100%;border-collapse:collapse;font-size:12px"><tbody>${contractRows.map(([label, val]) => `<tr><td style="padding:7px 10px;border-bottom:1px solid #eee;font-weight:600;width:40%">${label}</td><td style="padding:7px 10px;border-bottom:1px solid #eee">${val}</td></tr>`).join("")}</tbody></table><div style="margin-top:24px;padding:16px;background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px"><p style="font-size:13px;font-weight:700;margin-bottom:8px;color:#0a5c30">Scope of Work</p><p style="font-size:12px;color:#333;line-height:1.7">Green Touch Builders agrees to provide all labor, materials, equipment, supervision, and coordination necessary for the complete construction of <b>${proj.name}</b> for <b>${proj.client}</b> located at the project site. The Work includes but is not limited to all divisions of work as outlined in the proposal budget, general conditions, and associated scope documents. ${COMPANY.name} will perform the Work in accordance with the contract documents, drawings, specifications, and all applicable codes and regulations for the sum of <b>${money(total)}</b>.</p></div><div style="margin-top:16px;padding:16px;background:#fefce8;border:1px solid #fde68a;border-radius:8px"><p style="font-size:13px;font-weight:700;margin-bottom:8px;color:#92400e">Key Terms & Conditions</p><ul style="font-size:12px;color:#333;line-height:1.8;padding-left:20px"><li>Payment: Monthly AIA G702/G703 applications with 10% retainage until 50% completion, then retainage reduced to 5%.</li><li>Schedule of Values to be submitted within 14 days of Notice to Proceed.</li><li>Substantial Completion: ${totalWeeks} weeks from NTP, subject to weather and change orders.</li><li>Warranty: 1-year workmanship, manufacturer warranties assigned to Owner.</li><li>Insurance: $2M GL, $1M Auto, Workers Comp statutory, $5M Umbrella.</li><li>Change Orders: Written approval required before execution. 15-day pricing window.</li><li>Disputes: Mediation prior to litigation. Venue: Fairfax County, VA.</li></ul></div></section>`;
        case 19: return `<section class="pd-page"><h2 class="pd-h">Qualified Subcontractors</h2><p>Trade partners are pre-vetted for license, insurance, and performance history:</p><div style="display:flex;flex-wrap:wrap;gap:6px">${["Concrete", "Steel / Metals", "Carpentry", "Roofing & Waterproofing", "Glazing", "Drywall & Finishes", "Plumbing", "HVAC", "Electrical", "Fire Protection", "Security", "Low Voltage"].map(s => `<span style="font-size:11px;background:#eafaf0;color:#0a5c30;border:1px solid #bfe9cf;padding:3px 9px;border-radius:10px">${s}</span>`).join("")}</div></section>`;
        case 20: return `<section class="pd-page"><h2 class="pd-h">Certificate of Insurance</h2><table style="width:100%;border-collapse:collapse;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Coverage</th><th style="text-align:right;padding:7px 10px">Limit</th></tr></thead><tbody><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Commercial General Liability</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">$2,000,000 / $4,000,000</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Automobile Liability</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">$1,000,000</td></tr><tr><td style="padding:7px 10px;border-bottom:1px solid #eee">Workers Compensation</td><td style="text-align:right;padding:7px 10px;border-bottom:1px solid #eee">Statutory</td></tr><tr><td style="padding:7px 10px">Umbrella / Excess</td><td style="text-align:right;padding:7px 10px">$5,000,000</td></tr></tbody></table><p style="font-size:10px;color:#888;margin-top:8px;font-style:italic">Certificates issued naming ${proj.client} as additional insured upon award.</p></section>`;
        case 21: return `<section class="pd-page"><h2 class="pd-h">Acceptance & Signature</h2><p>By signing below, ${proj.client} accepts Proposal ${no} for ${money(total)} and authorizes Green Touch Builders to proceed per the contract documents.</p><div style="display:flex;gap:30px;margin-top:40px;flex-wrap:wrap"><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>${proj.client} — Authorized Signature</div></div><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>Date</div></div><div style="flex:1;min-width:180px"><div style="border-bottom:1px solid #333;height:34px;margin-bottom:6px"></div><div>${COMPANY.name} — ${pocName}</div></div></div></section>`;
        case 22: return `<section class="pd-page"><h2 class="pd-h">Your GreenTouch Team</h2><div style="display:flex;flex-wrap:wrap;gap:16px;justify-content:center">${tm.map(m => `<div style="text-align:center;width:120px"><div style="width:80px;height:80px;border-radius:50%;background:#0a5c30;color:#fff;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;margin:0 auto 8px">${initials(m.name)}</div><div style="font-weight:700;font-size:12px">${m.name}</div><div style="font-size:10px;color:#666">${m.role}</div>${assign?.pocId === m.name ? `<div style="margin-top:4px;color:#f59e0b;font-size:10px;font-weight:700">★ POC</div>` : ""}</div>`).join("")}</div></section>`;
        case 23: return `<section class="pd-page"><h2 class="pd-h">Executive Summary</h2><p>Green Touch Builders is pleased to submit this proposal for <b>${proj.name}</b>. Our approach combines deep local experience, disciplined pre-construction, and a proven team to deliver a successful project for <b>${proj.client}</b>.</p><div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:16px 0"><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Budget</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${money(total)}</div></div><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Schedule</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${totalWeeks} wks</div></div><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Size</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${(proj.sqft || 0).toLocaleString()} SF</div></div><div style="background:#eafaf0;border:1px solid #bfe9cf;border-radius:8px;padding:12px"><div style="font-size:11px;color:#0a5c30;font-weight:600">Delivery</div><div style="font-size:20px;font-weight:800;color:#0a5c30">${proj.type}</div></div></div><p><b>Key Differentiators:</b></p><ul><li>${pocName} personally oversees this proposal as ${pocMember?.role || "lead"}.</li><li>Our pre-construction process identifies savings before construction begins.</li><li>We deliver occupied renovations with zero business interruption.</li><li>Real-time project dashboards for complete transparency.</li></ul></section>`;
        case 24: return `<section class="pd-page"><h2 class="pd-h">Project Understanding</h2><p><b>${proj.name}</b> — ${proj.client}</p><p>Green Touch Builders has reviewed the project documents and understands the full scope of ${(proj.type || "construction").toLowerCase()} delivery for this ${(proj.sqft || 0).toLocaleString()} SF facility. Our proposal reflects a thorough understanding of existing conditions, owner requirements, and the logistical challenges specific to this project.</p><p><b>Project Scope:</b> ${proj.type} construction including all associated trades, general conditions, and closeout documentation as detailed in the budget section.</p><p><b>Key Challenges & Approach:</b> We have identified the critical path items and long-lead procurements needed to maintain the ${totalWeeks}-week schedule.</p></section>`;
        case 25: return `<section class="pd-page"><h2 class="pd-h">Scope Matrix</h2><p style="font-size:12px;color:#666;margin-bottom:10px">CSI MasterFormat divisions with scope inclusion for ${proj.name} (${money(proj.budget)})</p><table style="width:100%;border-collapse:collapse;font-size:12px"><thead><tr style="background:#0a5c30;color:#fff"><th style="text-align:left;padding:7px 10px">Div</th><th style="text-align:left;padding:7px 10px">Description</th><th style="text-align:center;padding:7px 10px">Included</th><th style="text-align:right;padding:7px 10px">Budget</th></tr></thead><tbody>${CSI.map(d => `<tr><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.code}</td><td style="padding:6px 10px;border-bottom:1px solid #eee">${d.name}</td><td style="text-align:center;padding:6px 10px;border-bottom:1px solid #eee;color:#0a5c30">✓</td><td style="text-align:right;padding:6px 10px;border-bottom:1px solid #eee">$${(proj.budget * d.pct).toFixed(1)}M</td></tr>`).join("")}</tbody></table></section>`;
        case 26: return `<section class="pd-page"><h2 class="pd-h">Exclusions</h2><p>The following items are excluded from this proposal unless specifically noted otherwise:</p><ul><li>Owner-furnished equipment and materials</li><li>Building permits, impact fees, and utility connection charges</li><li>Furniture, fixtures, and equipment (FF&E)</li><li>IT/data cabling (beyond rough-in)</li><li>Security systems (beyond rough-in)</li><li>Landscaping and site improvements beyond 5ft of foundation</li><li>Hazardous material abatement</li><li>Solar panels / renewable energy systems</li><li>Specialty testing and commissioning beyond standard</li><li>Overtime or premium time for schedule acceleration</li></ul></section>`;
        case 27: return `<section class="pd-page"><h2 class="pd-h">Assumptions</h2><p>This proposal is based on the following assumptions:</p><ul><li>Pricing valid for 30 days from ${today}.</li><li>Normal business hours (M-F, 7am-5pm). Weekend work at premium rates.</li><li>Unrestricted site access during normal hours.</li><li>Weather conditions appropriate for construction activities.</li><li>Materials available at current market pricing; escalation clause applies beyond 90 days.</li><li>Existing conditions are as represented in provided documents.</li><li>Utility services available at site boundary.</li><li>No hazardous materials encountered during construction.</li></ul></section>`;
        case 28: return `<section class="pd-page"><h2 class="pd-h">Safety Program</h2><p>Green Touch Builders maintains a comprehensive safety program in full compliance with OSHA 1926 standards:</p><ul><li>Site-specific safety plan developed before mobilization.</li><li>Daily toolbox talks covering task-specific hazards.</li><li>Weekly safety inspections by site superintendent.</li><li>Monthly safety audits by corporate safety officer.</li><li>EMR below 0.85 — among the best in the industry.</li><li>Zero lost-time incidents target on every project.</li><li>Subcontractor safety pre-qualification program.</li></ul></section>`;
        case 29: return `<section class="pd-page"><h2 class="pd-h">Quality Control Plan</h2><p>Our quality management process ensures every project meets or exceeds expectations:</p><ul><li><b>Pre-Construction:</b> Constructability review, submittal schedule, QC checklist development.</li><li><b>During Construction:</b> Daily reports with photos, milestone inspections, testing & commissioning.</li><li><b>Closeout:</b> Comprehensive punch list, O&M manual delivery, warranty orientation.</li><li><b>Post-Construction:</b> 30-day follow-up, 11-month warranty inspection, ongoing support.</li></ul></section>`;
        case 30: return `<section class="pd-page"><h2 class="pd-h">Communication Plan</h2><ul><li>Weekly progress meetings with written minutes distributed within 24 hours.</li><li>Daily field reports with progress photos uploaded to shared dashboard.</li><li>RFI response within 2 business days.</li><li>24/7 emergency contact: ${COMPANY.phone}.</li><li>Monthly AIA G702/G703 payment applications with detailed backup.</li><li>Change order proposals within 5 business days of discovery.</li><li>Owner portal with real-time schedule, budget, and document access.</li></ul></section>`;
        case 31: return `<section class="pd-page"><h2 class="pd-h">Change Order Process</h2><p>Green Touch uses a transparent, disciplined change order process:</p><ol><li><b>Discovery</b> — Change identified and documented with scope description.</li><li><b>Pricing</b> — Detailed proposal submitted within 5 business days.</li><li><b>Review</b> — Owner reviews with 3-day evaluation period.</li><li><b>Approval</b> — Written authorisation required before work proceeds.</li><li><b>Execution</b> — Change incorporated with full documentation.</li></ol><p>Emergency changes: Verbal approval accepted, written confirmation within 48 hours.</p></section>`;
        case 32: return `<section class="pd-page"><h2 class="pd-h">Warranty & Terms</h2><div style="margin-bottom:14px"><p style="font-weight:700">Workmanship Warranty</p><p>${COMPANY.name} warrants workmanship for 1 year from Substantial Completion. All manufacturer warranties for equipment and materials are assigned to the Owner.</p></div><div style="margin-bottom:14px"><p style="font-weight:700">Payment Terms</p><p>Monthly AIA G702/G703 applications. Net 30. 10% retainage on first 50% of work, reducing to 5% thereafter. Final payment upon completion and punch-list sign-off.</p></div><div style="margin-bottom:14px"><p style="font-weight:700">Insurance Requirements</p><p>$2M Commercial General Liability, $1M Auto Liability, Workers Comp (statutory), $5M Umbrella/Excess. Additional insured endorsements provided for Owner.</p></div><div><p style="font-weight:700">Dispute Resolution</p><p>Any disputes arising from this agreement shall first be submitted to mediation. If unresolved, binding arbitration per AAA Construction Industry Rules. Venue: Fairfax County, Virginia.</p></div></section>`;
        default: return `<section class="pd-page"><h2 class="pd-h">${t.page}</h2></section>`;
      }
    };

    const orderedPages = pages.sort((a, b) => {
      const idxA = templatesOrder.indexOf(a.page);
      const idxB = templatesOrder.indexOf(b.page);
      return (idxA === -1 ? 999 : idxA) - (idxB === -1 ? 999 : idxB);
    });

    const sections = orderedPages.map(t => pageHTML(t)).join("\n");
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
  };

  // ── Download/print/save helpers ──
  const handlePrintPDF = () => {
    const html = buildProposalHTML(generated, preset);
    const w = window.open("", "_blank");
    if (!w) { alert("Pop-up blocked. Allow pop-ups to download the PDF."); return; }
    w.document.write(html);
    w.document.close();
    setTimeout(() => w.print(), 400);
  };

  const handleDownload = () => {
    const html = previewRef?.innerHTML ? buildProposalHTML(generated, preset).replace(/<body>[\s\S]*<\/body>/, `<body>${previewRef.innerHTML}</body>`) : buildProposalHTML(generated, preset);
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

  const handleSaveDraft = () => {
    const proj = projects.find(p => p.id === selectedProject);
    if (!proj) return;
    const content = previewRef?.innerHTML || proposalHTML;
    localStorage.setItem(`gtb_proposal_draft_${selectedProject}`, content);
    alert("Draft saved to browser storage.");
  };

  const handleDownloadHTML = () => {
    handleDownload();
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

      {/* ── Template Edit Modal ── */}
      {editTplModal && editingTemplate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setEditTplModal(false)}>
          <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-6 w-full max-w-md mx-4 shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold">Edit Template #{editingTemplate.n}</h2>
              <Button variant="ghost" size="icon" onClick={() => setEditTplModal(false)}>
                <X className="w-4 h-4" />
              </Button>
            </div>
            <div className="space-y-3">
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Title</label>
                <Input value={editingTemplate.page || ""}
                  onChange={e => setEditingTemplate({...editingTemplate, page: e.target.value})}
                  className="bg-zinc-800 border-zinc-700" />
              </div>
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Description</label>
                <Textarea value={editingTemplate.desc || ""}
                  onChange={e => setEditingTemplate({...editingTemplate, desc: e.target.value})}
                  rows={3} className="bg-zinc-800 border-zinc-700 resize-y" />
              </div>
              <div>
                <label className="text-xs text-zinc-400 mb-1 block">Category</label>
                <Input value={editingTemplate.cat || ""}
                  onChange={e => setEditingTemplate({...editingTemplate, cat: e.target.value})}
                  className="bg-zinc-800 border-zinc-700" />
              </div>
              <div className="flex items-center gap-2">
                <label className="text-xs text-zinc-400">Required</label>
                <input type="checkbox" checked={!!editingTemplate.req}
                  onChange={e => setEditingTemplate({...editingTemplate, req: e.target.checked})}
                  className="accent-emerald-500" />
              </div>
            </div>
            <div className="flex gap-2 mt-6">
              <Button onClick={handleSaveTemplate} className="bg-emerald-600 hover:bg-emerald-500 flex-1">
                <Check className="w-4 h-4 mr-1" /> Save Template
              </Button>
              <Button variant="outline" onClick={() => setEditTplModal(false)} className="border-zinc-700">Cancel</Button>
            </div>
          </div>
        </div>
      )}

      {/* ── Team Assignment Modal ── */}
      {teamAssignModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" onClick={() => setTeamAssignModal(false)}>
          <div className="bg-zinc-900 border border-zinc-700 rounded-xl p-6 w-full max-w-lg mx-4 shadow-2xl" onClick={e => e.stopPropagation()}>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold flex items-center gap-2"><Users className="w-5 h-5 text-emerald-400" /> Team Assignment</h2>
              <Button variant="ghost" size="icon" onClick={() => setTeamAssignModal(false)}>
                <X className="w-4 h-4" />
              </Button>
            </div>
            <p className="text-xs text-muted-foreground mb-4">
              Select team members for <span className="text-emerald-400 font-medium">{projects.find(p => p.id === selectedProject)?.name || "selected project"}</span>. Mark one as Point of Contact.
            </p>
            <div className="space-y-2 max-h-[50vh] overflow-y-auto">
              {hierarchyOrder.map(level => {
                const members = team.filter(m => teamHierarchy(m) === level);
                if (!members.length) return null;
                const assign = projectTeamAssign[selectedProject] || { memberIds: [], pocId: null };
                return (
                  <div key={level}>
                    <div className="text-xs font-semibold text-emerald-400 mb-1 uppercase tracking-wider">{level}</div>
                    {members.map(m => {
                      const isAssigned = assign.memberIds.includes(m.name);
                      const isPoc = assign.pocId === m.name;
                      return (
                        <div key={m.name}
                          className={cn(
                            "flex items-center gap-2 px-3 py-2 rounded-lg border text-sm transition-all cursor-pointer",
                            isAssigned
                              ? "border-emerald-500/50 bg-emerald-500/10"
                              : "border-zinc-800 bg-zinc-900/50 hover:border-zinc-700"
                          )}
                        >
                          <input type="checkbox" checked={isAssigned}
                            onChange={() => toggleTeamMember(m.name)}
                            className="accent-emerald-500 shrink-0" />
                          <div className="w-7 h-7 rounded-full bg-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-xs shrink-0">
                            {m.name.charAt(0)}
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="font-medium">{m.name}</div>
                            <div className="text-xs text-muted-foreground">{m.role}</div>
                          </div>
                          {isPoc ? (
                            <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 text-[10px] flex items-center gap-1">
                              <Crown className="w-3 h-3" /> POC
                            </Badge>
                          ) : isAssigned && (
                            <Button size="sm" variant="ghost" className="text-[10px] text-zinc-500 hover:text-emerald-400 h-6 px-2"
                              onClick={() => setPoc(m.name)}>
                              Set POC
                            </Button>
                          )}
                        </div>
                      );
                    })}
                  </div>
                );
              })}
            </div>
            {!team.length && <p className="text-sm text-muted-foreground text-center py-4">No team members available.</p>}
            <div className="flex gap-2 mt-4">
              <Button onClick={() => setTeamAssignModal(false)} className="bg-emerald-600 hover:bg-emerald-500 flex-1">
                <Check className="w-4 h-4 mr-1" /> Done
              </Button>
            </div>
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
            {templates.map((t, idx) => {
              const isSel = selectedTemplates.includes(t.page) || selectedTemplates.includes(String(t.n));
              const isDisabled = t.disabled;
              return (
                <div key={t.n}
                  className={cn(
                    "p-3 rounded-lg border transition-all text-sm group",
                    isDisabled
                      ? "border-zinc-800/50 bg-zinc-900/20 text-zinc-600 opacity-60"
                      : isSel
                        ? "border-emerald-500 bg-emerald-500/10 text-emerald-300"
                        : "border-zinc-800 bg-zinc-900/50 hover:border-zinc-700 text-zinc-300"
                  )}
                >
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs text-emerald-400">#{t.n}</span>
                    <span className="font-medium flex-1 truncate">{t.page}</span>
                    {t.req && <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 text-[10px]">Required</Badge>}
                  </div>
                  {t.cat && <div className="text-[10px] text-muted-foreground mt-0.5 ml-7">{t.cat}</div>}
                  {t.desc && <div className="text-[10px] text-zinc-500 mt-0.5 ml-7 truncate">{t.desc}</div>}
                  {isSel && <div className="text-[10px] text-emerald-400 mt-0.5 ml-7">✓ Selected</div>}
                  <div className="flex gap-1 mt-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <Button size="sm" variant="ghost" className="text-[10px] text-zinc-400 hover:text-white h-6 px-1.5"
                      onClick={() => openEditTpl(t)}>
                      <Pencil className="w-3 h-3" />
                    </Button>
                    <Button size="sm" variant="ghost" className="text-[10px] text-zinc-400 hover:text-white h-6 px-1.5"
                      onClick={() => moveTemplate(idx, -1)} disabled={idx === 0}>
                      <GripVertical className="w-3 h-3 rotate-90" />
                    </Button>
                    <Button size="sm" variant="ghost" className="text-[10px] text-zinc-400 hover:text-white h-6 px-1.5"
                      onClick={() => moveTemplate(idx, 1)} disabled={idx === templates.length - 1}>
                      <GripVertical className="w-3 h-3 -rotate-90" />
                    </Button>
                    <Button size="sm" variant="ghost"
                      className={cn("text-[10px] h-6 px-1.5", isDisabled ? "text-emerald-400 hover:text-emerald-300" : "text-zinc-400 hover:text-white")}
                      onClick={() => toggleTemplateEnabled(t)}>
                      {isDisabled ? "Enable" : "Disable"}
                    </Button>
                    <Button size="sm" variant="ghost" className="text-[10px] text-zinc-400 hover:text-emerald-300 h-6 px-1.5"
                      onClick={() => { setTemplateDetail(t); }}>
                      <Eye className="w-3 h-3" />
                    </Button>
                  </div>
                </div>
              );
            })}
          </div>
          {!templates.length && <p className="text-sm text-muted-foreground text-center py-8">No templates loaded.</p>}
          <p className="text-xs text-zinc-600 mt-3 text-center">Click a template's eye icon to see details. Selected templates are used in Generate.</p>
        </TabsContent>

        {/* ─── Team Tab ─── */}
        <TabsContent value="team">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-medium text-muted-foreground">Team Members</h2>
            {selectedProject && (
              <Button size="sm" variant="outline" onClick={openTeamAssign}
                className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10">
                <Users className="w-4 h-4 mr-1" /> Assign Team
              </Button>
            )}
          </div>
          {hierarchyOrder.map(level => {
            const members = team.filter(m => teamHierarchy(m) === level);
            if (!members.length) return null;
            const assign = projectTeamAssign[selectedProject] || { memberIds: [], pocId: null };
            return (
              <div key={level} className="mb-4">
                <div className="text-xs font-semibold text-emerald-400 mb-2 uppercase tracking-wider border-b border-zinc-800 pb-1">{level}</div>
                <div className="grid sm:grid-cols-2 gap-2">
                  {members.map((m) => {
                    const isAssigned = assign.memberIds.includes(m.name);
                    const isPoc = assign.pocId === m.name;
                    return (
                      <Card key={m.name} className={cn("glass", isAssigned && "border-emerald-500/30")}>
                        <CardContent className="p-3">
                          <div className="flex items-start gap-3">
                            <div className="w-10 h-10 rounded-full bg-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-sm shrink-0">
                              {m.name?.charAt(0)}
                            </div>
                            <div className="min-w-0 flex-1">
                              <div className="flex items-center gap-2">
                                <span className="font-semibold text-sm">{m.name}</span>
                                {isPoc && <Crown className="w-4 h-4 text-amber-400" title="Point of Contact" />}
                                {isAssigned && !isPoc && <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30 text-[10px]">Assigned</Badge>}
                              </div>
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
                    );
                  })}
                </div>
              </div>
            );
          })}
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
                  {templates.filter(t => !t.disabled).map((t) => {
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
              {selectedProject && (
                <div className="flex items-center gap-2">
                  <Button
                    onClick={() => handleGenerate("full")}
                    disabled={!selectedProject || generating}
                    className="bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950 font-semibold"
                    size="lg"
                  >
                    {generating ? <><Loader2 className="w-4 h-4 mr-2 animate-spin" /> Generating...</> : <><Send className="w-4 h-4 mr-2" /> Generate Proposal</>}
                  </Button>
                  <Button
                    onClick={() => handleGenerate("quick")}
                    disabled={generating}
                    variant="outline"
                    size="lg"
                    className="border-amber-500/30 text-amber-400 hover:bg-amber-500/10"
                  >
                    {generating ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Sparkles className="w-4 h-4 mr-2" />}
                    Quick Bid
                  </Button>
                </div>
              )}
              {generated?.ok && (
                <div className="border border-emerald-500/30 bg-emerald-500/5 rounded-lg p-4">
                  <div className="flex items-center gap-2 mb-2">
                    <Check className="w-5 h-5 text-emerald-400" />
                    <span className="font-semibold text-emerald-400">Proposal Generated</span>
                    {generated.preset === "quick" && (
                      <Badge className="bg-amber-500/10 text-amber-400 border-amber-500/30 text-[10px]">Quick Bid</Badge>
                    )}
                  </div>
                  <div className="text-sm space-y-1 text-muted-foreground">
                    <p><span className="font-medium text-foreground">Project:</span> {generated.project}</p>
                    <p><span className="font-medium text-foreground">Templates:</span> {generated.templates_used} pages</p>
                    <div className="flex flex-wrap gap-1 mt-2">
                      {(generated.template_names || generated.preset === "quick" ? ["Cover", "Budget", "Signature"] : generated.template_names)?.map((n: string) => (
                        <Badge key={n} variant="outline" className="text-[10px] border-emerald-500/30 text-emerald-400">{n}</Badge>
                      ))}
                    </div>
                    <p className="text-xs mt-2 font-mono text-emerald-400/70">ID: {generated.id}</p>
                  </div>
                </div>
              )}

              {/* ── Editable Preview ── */}
              {(proposalHTML || editedHTML) && (
                <div className="mt-6">
                  <div className="flex items-center gap-2 mb-3 flex-wrap">
                    <Eye className="w-4 h-4 text-emerald-400" />
                    <span className="text-sm font-semibold text-emerald-400">Document Preview</span>
                    <span className="text-xs text-zinc-500">(editable — click to edit any text)</span>
                    <div className="ml-auto flex gap-2">
                      <Button onClick={handleSaveDraft} size="sm" variant="outline"
                        className="border-zinc-700 text-zinc-300 hover:text-white">
                        <Check className="w-3.5 h-3.5 mr-1" /> Save Draft
                      </Button>
                      <Button onClick={handlePrintPDF} size="sm" variant="outline"
                        className="border-blue-500/30 text-blue-400 hover:bg-blue-500/10">
                        <FileText className="w-3.5 h-3.5 mr-1" /> Download PDF
                      </Button>
                      <Button onClick={handleDownloadHTML} size="sm" variant="outline"
                        className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10">
                        <Download className="w-3.5 h-3.5 mr-1" /> Download HTML
                      </Button>
                    </div>
                  </div>
                  <div
                    ref={setPreviewRef}
                    contentEditable
                    suppressContentEditableWarning
                    className="bg-white rounded-lg shadow-2xl overflow-y-auto max-h-[70vh] border border-zinc-300 p-4 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 prose prose-sm max-w-none"
                    dangerouslySetInnerHTML={{ __html: editedHTML || proposalHTML }}
                    onInput={(e) => setEditedHTML((e.target as HTMLDivElement).innerHTML)}
                  />
                  <div className="flex gap-2 mt-2 text-xs text-zinc-500">
                    <span>💡 Tip: Edit any text directly in the preview above. Click Save Draft to keep your changes, then download.</span>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}