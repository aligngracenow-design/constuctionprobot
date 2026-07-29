import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { cn } from "@/lib/utils";
import { buildProposalHTML } from "@/lib/proposal-render";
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
    }).catch((e) => { console.error('[ProposalEngine] fetchData failed:', e); setLoading(false); });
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
      setPreset(p);
      setGenerated(d);
      const html = buildProposalHTML({selectedProject, projects, templates, team, projectTeamAssign, templatesOrder, overrideGenerated: d, overridePreset: p});
      setProposalHTML(html);
      setEditedHTML(html);
    } catch (e) { console.error("[ProposalEngine] Generate error:", e); }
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
    } catch (e) { console.error('[ProposalEngine] Delete failed:', e); }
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
    } catch (e) { console.error('[ProposalEngine] Status change failed:', e); }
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

  const handleSaveTemplate = async () => {
    if (!editingTemplate) return;
    try {
      await fetch("/api/proposals/templates/update", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(editingTemplate),
      });
    } catch (e) {
      console.error("[ProposalEngine] Template save failed:", e);
    }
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

  // ── Download/print/save helpers ──
  const handlePrintPDF = () => {
    const html = (editedHTML && editedHTML !== proposalHTML ? editedHTML : previewRef?.innerHTML)
      || buildProposalHTML({selectedProject, projects, templates, team, projectTeamAssign, templatesOrder, overrideGenerated: generated, overridePreset: preset});
    const w = window.open("", "_blank");
    if (!w) { alert("Pop-up blocked. Allow pop-ups to download the PDF."); return; }
    w.document.write(html);
    w.document.close();
    setTimeout(() => w.print(), 400);
  };

  const handleDownload = () => {
    const html = previewRef?.innerHTML ? buildProposalHTML({selectedProject, projects, templates, team, projectTeamAssign, templatesOrder, overrideGenerated: generated, overridePreset: preset}).replace(/<body>[\s\S]*<\/body>/, `<body>${previewRef.innerHTML}</body>`) : buildProposalHTML({selectedProject, projects, templates, team, projectTeamAssign, templatesOrder, overrideGenerated: generated, overridePreset: preset});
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
      <div className="flex items-center gap-3 mb-6 flex-wrap">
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
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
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
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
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
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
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
                    <p><span className="font-medium text-foreground">Project:</span> {generated.project_name || generated.project?.name || ''}</p>
                    <p><span className="font-medium text-foreground">Templates:</span> {generated.templates_used || generated.sections_count || 0} pages</p>
                    <div className="flex flex-wrap gap-1 mt-2">
                      {(generated.preset === "quick" ? ["Cover", "Budget", "Signature"] : (generated.template_names || [])).map((n: string) => (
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
                  {/* Mobile: simplified preview summary instead of full HTML */}
                  <div className="block md:hidden border border-zinc-800 rounded-lg p-4 space-y-2">
                    <p className="text-sm font-semibold text-emerald-400">📱 Proposal Summary</p>
                    <p className="text-xs text-muted-foreground">Full editable preview available on desktop.</p>
                    <div className="text-xs space-y-1 text-zinc-300">
                      <p>Project: {generated?.project_name || generated?.project?.name || selectedProject}</p>
                      <p>Templates: {generated?.templates_used || generated?.sections_count || 0} pages</p>
                      <p>ID: {generated?.id || ''}</p>
                    </div>
                    <div className="flex gap-2 mt-3">
                      <Button size="sm" variant="outline" onClick={handleDownloadHTML} className="text-xs border-emerald-500/30">
                        <Download className="w-3 h-3 mr-1" /> Download HTML
                      </Button>
                      <Button size="sm" variant="outline" onClick={handlePrintPDF} className="text-xs border-blue-500/30">
                        <FileText className="w-3 h-3 mr-1" /> Download PDF
                      </Button>
                    </div>
                  </div>
                  <div
                    ref={setPreviewRef}
                    contentEditable
                    suppressContentEditableWarning
                    className="hidden md:block bg-white rounded-lg shadow-2xl overflow-y-auto max-h-[70vh] border border-zinc-300 p-4 focus:outline-none focus:ring-2 focus:ring-emerald-500/50 prose prose-sm max-w-none"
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