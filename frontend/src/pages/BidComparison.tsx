import { useState, useEffect, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription,
} from "@/components/ui/dialog";
import {
  ArrowLeft, GitCompare, Upload, CheckCircle2, X, AlertTriangle,
  TrendingDown, Building2, MapPin, Send, RefreshCw,
  Check, ShieldCheck, Clock, Download, FileText, Plus, Star, Users,
} from "lucide-react";

const CSI_DIVISIONS = [
  { div: "Div 01", name: "General Requirements", trade: "Div 01 - General Requirements" },
  { div: "Div 02", name: "Existing Conditions / Demo", trade: "Div 02 - Existing Conditions / Demo" },
  { div: "Div 03", name: "Concrete", trade: "Div 03 - Concrete" },
  { div: "Div 04", name: "Masonry", trade: "Div 04 - Masonry" },
  { div: "Div 05", name: "Metals", trade: "Div 05 - Metals" },
  { div: "Div 06", name: "Wood / Plastics / Composites", trade: "Div 06 - Wood / Plastics / Composites" },
  { div: "Div 07", name: "Thermal & Moisture Protection", trade: "Div 07 - Thermal & Moisture Protection" },
  { div: "Div 08", name: "Openings (Windows, Doors)", trade: "Div 08 - Openings (Windows, Doors)" },
  { div: "Div 09", name: "Finishes (Flooring, Paint)", trade: "Div 09 - Finishes (Flooring, Paint)" },
  { div: "Div 10", name: "Specialties", trade: "Div 10 - Specialties" },
  { div: "Div 11", name: "Equipment", trade: "Div 11 - Equipment" },
  { div: "Div 12", name: "Furnishings", trade: "Div 12 - Furnishings" },
  { div: "Div 13", name: "Special Construction", trade: "Div 13 - Special Construction" },
  { div: "Div 14", name: "Conveying Equipment", trade: "Div 14 - Conveying Equipment" },
  { div: "Div 15", name: "Mechanical / Electrical / Plumbing (MEP)", trade: "Div 15 - Mechanical / Electrical / Plumbing (MEP)" },
  { div: "Div 16", name: "Fire Alarm, Security, Data, AV", trade: "Div 16 - Fire Alarm, Security, Data, AV, Process" },
];

const fmtMoney = (n: number) => `$${(n || 0).toLocaleString("en-US", { maximumFractionDigits: 0 })}`;

const StarRating = ({ rating }: { rating: number }) => {
  const stars = Math.round(rating || 0);
  return (
    <span className="flex items-center gap-0.5">
      {[1, 2, 3, 4, 5].map(s => (
        <Star key={s} className={`w-3 h-3 ${s <= stars ? "text-amber-400 fill-amber-400" : "text-zinc-600"}`} />
      ))}
    </span>
  );
};

export default function BidComparison({ onBack }: { onBack: () => void }) {
  const [selectedProject, setSelectedProject] = useState("Peterson Restaurant");
  const [bids, setBids] = useState<any[]>([]);
  const [comparison, setComparison] = useState<any>(null);
  const [csiTracker, setCsiTracker] = useState<any[]>([]);
  const [captives, setCaptives] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);
  const [selectedTrade, setSelectedTrade] = useState("Div 15 - Mechanical / Electrical / Plumbing (MEP)");
  const [showContract, setShowContract] = useState(false);
  const [contractData, setContractData] = useState<any>(null);
  const [subSearchResults, setSubSearchResults] = useState<any[]>([]);
  const [searching, setSearching] = useState(false);
  const [selectedSubIds, setSelectedSubIds] = useState<string[]>([]);
  const [bidRequests, setBidRequests] = useState<any[]>([]);
  const [showSubFinder, setShowSubFinder] = useState(false);
  const [csiCoverage, setCsiCoverage] = useState<any[]>([]);
  const [uploadForm, setUploadForm] = useState({ trade: "Div 03 - Concrete", contractor: "", contractorLocation: "", rawText: "" });
  const [message, setMessage] = useState("");

  // Sub Directory state
  const [subDirectory, setSubDirectory] = useState<any[]>([]);
  const [subDirSearch, setSubDirSearch] = useState("");
  const [subDirLoading, setSubDirLoading] = useState(false);
  const [showSubDir, setShowSubDir] = useState(false);

  // Bulk Import state
  const [showBulkImport, setShowBulkImport] = useState(false);
  const [csvText, setCsvText] = useState("");
  const [importResults, setImportResults] = useState<{ ok: boolean; imported: number; errors: any[] } | null>(null);
  const [importing, setImporting] = useState(false);

  // Proposal state
  const [showProposalSuccess, setShowProposalSuccess] = useState(false);
  const [proposalContract, setProposalContract] = useState<any>(null);

  // Recommended Subs state
  const [recommendedSubs, setRecommendedSubs] = useState<any[]>([]);
  const [recSubsLoading, setRecSubsLoading] = useState(false);
  const [showRecommended, setShowRecommended] = useState(false);

  const projectEncoded = encodeURIComponent(selectedProject);

  const fetchAll = useCallback(async () => {
    try {
      const [bidsRes, csiRes, capRes, reqRes] = await Promise.all([
        fetch(`/api/bids/${projectEncoded}`).then(r => r.json()),
        fetch(`/api/bids/csi-tracker/${projectEncoded}`).then(r => r.json()),
        fetch(`/api/captives`).then(r => r.json()),
        fetch(`/api/bids/requests/${projectEncoded}`).then(r => r.json()),
      ]);
      setBids(bidsRes || []);
      setCsiTracker(csiRes || []);
      setCaptives(capRes || []);
      setBidRequests(reqRes || []);
    } catch { /* server may be starting */ }
  }, [projectEncoded]);

  const fetchComparison = useCallback(async () => {
    try {
      const res = await fetch(`/api/bids/compare`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ project: selectedProject, trade: selectedTrade }),
      });
      const data = await res.json();
      if (!data.error) setComparison(data);
      else setComparison(null);
    } catch { /* ignore */ }
  }, [selectedProject, selectedTrade]);

  useEffect(() => { fetchAll(); }, [fetchAll]);
  useEffect(() => { fetchComparison(); }, [fetchComparison]);

  const handleUpload = async () => {
    setUploading(true);
    try {
      const res = await fetch(`/api/bids/upload`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          raw_text: uploadForm.rawText,
          project: selectedProject,
          trade: uploadForm.trade,
          contractor: uploadForm.contractor,
          contractor_location: uploadForm.contractorLocation,
        }),
      });
      const data = await res.json();
      if (data.error) { setMessage(`Error: ${data.error}`); }
      else {
        setMessage(`Bid uploaded: ${data.contractor || "Unknown"} — ${fmtMoney(data.base_price || 0)}`);
        setUploadForm({ ...uploadForm, contractor: "", contractorLocation: "", rawText: "" });
        fetchAll();
        fetchComparison();
      }
    } catch { setMessage("Upload failed — server may be restarting"); }
    setUploading(false);
    setTimeout(() => setMessage(""), 4000);
  };

  const handleGenerateContract = async () => {
    try {
      const res = await fetch(`/api/bids/contract`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ project: selectedProject, trade: selectedTrade, contractor: comparison?.best_deal }),
      });
      const data = await res.json();
      setContractData(data);
      setShowContract(true);
    } catch { setMessage("Contract generation failed"); }
  };

  const handleRegisterCaptive = async (name: string) => {
    try {
      await fetch(`/api/captives/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, project: selectedProject }),
      });
      setMessage(`${name} registered for ${selectedProject}`);
      fetchComparison();
    } catch { setMessage("Registration failed"); }
    setTimeout(() => setMessage(""), 3000);
  };

  const handleSubSearch = async (trade: string) => {
    setSearching(true);
    try {
      const res = await fetch(`/api/subs/search?trade=${encodeURIComponent(trade)}`);
      const data = await res.json();
      setSubSearchResults(data || []);
    } catch { setSubSearchResults([]); }
    setSearching(false);
  };

  const handleSendBidRequests = async () => {
    try {
      const res = await fetch(`/api/bids/request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sub_ids: selectedSubIds, project: selectedProject, trade: selectedTrade }),
      });
      const data = await res.json();
      if (data.sent) {
        setMessage(`${data.sent} bid request(s) sent!`);
        setSelectedSubIds([]);
        setSubSearchResults([]);
        fetchAll();
      }
    } catch { setMessage("Failed to send requests"); }
    setTimeout(() => setMessage(""), 4000);
  };

  const toggleSubSelect = (id: string) => {
    setSelectedSubIds(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]);
  };

  const fetchCoverage = async () => {
    try {
      const res = await fetch(`/api/subs/coverage/${projectEncoded}`);
      const data = await res.json();
      setCsiCoverage(data || []);
    } catch { /* ignore */ }
  };

  useEffect(() => { if (showSubFinder) fetchCoverage(); }, [showSubFinder, projectEncoded]);

  // --- Sub Directory handlers ---
  const handleSubDirSearch = async (trade?: string) => {
    setSubDirLoading(true);
    try {
      const res = await fetch(`/api/subs/search?trade=${encodeURIComponent(trade || selectedTrade)}`);
      const data = await res.json();
      setSubDirectory(data || []);
    } catch { setSubDirectory([]); }
    setSubDirLoading(false);
  };

  // --- Bulk Import handlers ---
  const handleBulkImport = async () => {
    setImporting(true);
    setImportResults(null);
    try {
      const res = await fetch(`/api/subs/bulk-import`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ csv_text: csvText }),
      });
      const data = await res.json();
      setImportResults(data);
      if (data.ok) {
        setMessage(`Imported ${data.imported} subs, ${(data.errors || []).length} errors`);
        handleSubDirSearch();
      } else {
        setMessage(`Import failed: ${data.error || "Unknown error"}`);
      }
    } catch { setMessage("Bulk import failed — server may be restarting"); }
    setImporting(false);
    setTimeout(() => setMessage(""), 6000);
  };

  // --- Add to Proposal handler ---
  const handleAddToProposal = async () => {
    try {
      const bestBid = bids.find(b => b.contractor === bestDeal && b.trade === selectedTrade);
      const payload = {
        project_id: selectedProject,
        trade: selectedTrade,
        contractor_name: bestDeal || "",
        base_price: bestBid?.base_price || 0,
        true_cost: bestBid?.true_cost || bestBid?.base_price || 0,
        scope_items: scopeItems,
        inclusions: bestBid?.inclusions || [],
        exclusions: bestBid?.exclusions || [],
      };
      const res = await fetch(`/api/bids/winning-bid`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      setProposalContract(data.contract || data);
      setShowProposalSuccess(true);
      setMessage(`✅ Contract added to proposal! ${data.contract?.summary ? `— ${data.contract.summary}` : ""}`);
    } catch { setMessage("Failed to add to proposal"); }
    setTimeout(() => setMessage(""), 5000);
  };

  // --- Recommended Subs handlers ---
  const handleFetchRecommendedSubs = async () => {
    setRecSubsLoading(true);
    try {
      const res = await fetch(`/api/subs/search?trade=${encodeURIComponent(selectedTrade)}`);
      const data = await res.json();
      const sorted = (data || []).sort((a: any, b: any) => (b.rating || 0) - (a.rating || 0));
      setRecommendedSubs(sorted);
      setShowRecommended(true);
    } catch { setRecommendedSubs([]); }
    setRecSubsLoading(false);
  };

  const handleSendBidRequestToSub = async (subId: string) => {
    try {
      const res = await fetch(`/api/bids/request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sub_ids: [subId], project: selectedProject, trade: selectedTrade }),
      });
      const data = await res.json();
      if (data.sent) {
        setMessage(`Bid request sent to 1 sub!`);
        fetchAll();
      }
    } catch { setMessage("Failed to send bid request"); }
    setTimeout(() => setMessage(""), 4000);
  };

  // Filter bids for selected trade
  const tradeBids = comparison?.bids || bids.filter(b => b.trade === selectedTrade);
  const bestDeal = comparison?.best_deal;
  const scopeItems = comparison?.scope_gap_matrix?.items || [];
  const scopeMatrix = comparison?.scope_gap_matrix?.matrix || {};
  const trueCostRanking = comparison?.true_cost_ranking || [];
  const captiveWarnings = comparison?.captive_warnings || [];
  const anomalyFlags = comparison?.anomaly_flags || [];

  const statusColor = (status: string) => {
    if (status === "complete" || status === "covered") return "border-emerald-500/30 bg-emerald-500/5 text-emerald-400";
    if (status === "partial") return "border-amber-500/30 bg-amber-500/5 text-amber-400";
    return "border-red-500/30 bg-red-500/5 text-red-400";
  };

  // Filter sub directory by search
  const filteredSubDir = subDirectory.filter(s => {
    if (!subDirSearch) return true;
    const q = subDirSearch.toLowerCase();
    return (s.name || "").toLowerCase().includes(q) || (s.trade || "").toLowerCase().includes(q);
  });

  return (
    <div className="min-h-screen bg-background p-4 sm:p-6 lg:p-8">
      {/* Header */}
      <div className="flex items-center gap-4 mb-6">
        <Button variant="outline" size="sm" onClick={onBack}><ArrowLeft className="w-4 h-4 mr-1" />Back</Button>
        <div className="flex-1">
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <GitCompare className="w-6 h-6 text-emerald-400" />Bid Comparison
          </h1>
          <p className="text-sm text-muted-foreground">3 bids per trade. Real best deal, not lowest number.</p>
        </div>
        {comparison && (
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              const blob = new Blob([JSON.stringify(comparison, null, 2)], { type: "application/json" });
              const url = URL.createObjectURL(blob);
              const a = document.createElement("a");
              a.href = url;
              a.download = `bid-comparison-${selectedProject.replace(/[^a-zA-Z0-9]/g, "-")}.json`;
              a.click();
              URL.revokeObjectURL(url);
            }}
            className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10"
          >
            <Download className="w-4 h-4 mr-1" />Export
          </Button>
        )}
      </div>

      {message && (
        <div className="mb-4 p-3 rounded-lg border border-emerald-500/30 bg-emerald-500/5 text-emerald-400 text-sm">{message}</div>
      )}

      {/* Project Selector */}
      <div className="mb-6 flex gap-3 items-end">
        <div className="flex-1">
          <label className="text-xs text-muted-foreground mb-1 block">Project</label>
          <Input value={selectedProject} onChange={e => setSelectedProject(e.target.value)} placeholder="Project name" />
        </div>
        <Button variant="outline" size="sm" onClick={fetchAll}><RefreshCw className="w-4 h-4 mr-1" />Refresh</Button>
      </div>

      {/* CSI 16-Division Tracker */}
      <Card className="mb-6 border-zinc-800">
        <CardHeader><CardTitle className="text-sm">CSI 16-Division Tracker</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
            {(csiTracker.length ? csiTracker : CSI_DIVISIONS.map((d, i) => ({ division: d.div, name: d.name, bid_count: 0, status: "missing" }))).map((d, i) => (
              <button
                key={i}
                onClick={() => setSelectedTrade(d.name?.includes("Div") ? `${d.division || d.division} - ${d.name}` : d.name || CSI_DIVISIONS[i]?.trade || "")}
                className={`p-2 rounded-lg border text-left transition hover:border-emerald-500/50 ${statusColor(d.status)} ${selectedTrade.includes(d.division || d.div || "") ? "ring-1 ring-emerald-500/50" : ""}`}
              >
                <div className="text-xs font-bold">{d.division || CSI_DIVISIONS[i]?.div}</div>
                <div className="text-xs text-muted-foreground truncate">{(d.name || CSI_DIVISIONS[i]?.name || "").replace(/^(Div \d+\s*-\s*)/, "")}</div>
                <Badge variant="outline" className={`mt-1 text-xs ${d.bid_count >= 3 ? "text-emerald-400" : d.bid_count > 0 ? "text-amber-400" : "text-red-400"}`}>
                  {d.bid_count || 0} bids
                </Badge>
              </button>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Bid Upload Zone */}
      <Card className="mb-6 border-zinc-800">
        <CardHeader><CardTitle className="text-sm flex items-center gap-2"><Upload className="w-4 h-4" />Upload Bid</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="text-xs text-muted-foreground">Trade (CSI Division)</label>
              <select className="w-full bg-zinc-900 border border-zinc-700 rounded-md px-3 py-2 text-sm" value={uploadForm.trade} onChange={e => setUploadForm({ ...uploadForm, trade: e.target.value })}>
                {CSI_DIVISIONS.map(d => <option key={d.trade} value={d.trade}>{d.trade}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Contractor Name</label>
              <Input value={uploadForm.contractor} onChange={e => setUploadForm({ ...uploadForm, contractor: e.target.value })} placeholder="ABC Mechanical" />
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Contractor Location</label>
              <Input value={uploadForm.contractorLocation} onChange={e => setUploadForm({ ...uploadForm, contractorLocation: e.target.value })} placeholder="Philadelphia, PA 19101" />
            </div>
          </div>
          <div>
            <label className="text-xs text-muted-foreground">Bid Text (paste proposal text or upload PDF content)</label>
            <Textarea rows={5} value={uploadForm.rawText} onChange={e => setUploadForm({ ...uploadForm, rawText: e.target.value })} placeholder="Paste the subcontractor proposal text here..." />
          </div>
          <Button onClick={handleUpload} disabled={uploading || !uploadForm.rawText} className="bg-emerald-500 hover:bg-emerald-400 text-emerald-950 font-semibold">
            {uploading ? <RefreshCw className="w-4 h-4 mr-2 animate-spin" /> : <Upload className="w-4 h-4 mr-2" />}
            {uploading ? "Uploading..." : "Upload Bid"}
          </Button>
        </CardContent>
      </Card>

      {/* Bid Cards */}
      {tradeBids.length > 0 && (
        <div className="mb-6">
          <h2 className="text-lg font-semibold mb-3">{selectedTrade} — {tradeBids.length} Bid(s)</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {tradeBids.map((bid, i) => {
              const isBest = bestDeal === bid.contractor;
              const anomaly = anomalyFlags.find((a: any) => a.bid === bid.contractor);
              return (
                <Card key={i} className={`border-zinc-800 ${isBest ? "border-2 border-emerald-500/50" : ""}`}>
                  {isBest && (
                    <div className="bg-emerald-500/10 px-3 py-1 flex items-center justify-between">
                      <Badge className="bg-emerald-500 text-emerald-950 font-bold">BEST DEAL</Badge>
                      <Button
                        size="sm"
                        variant="ghost"
                        className="text-xs text-emerald-400 hover:text-emerald-300 hover:bg-emerald-500/10 h-7 px-2"
                        onClick={handleAddToProposal}
                      >
                        <FileText className="w-3 h-3 mr-1" />Add to Proposal
                      </Button>
                    </div>
                  )}
                  <CardContent className="pt-4">
                    <div className="flex items-start justify-between mb-2">
                      <div>
                        <h3 className="text-lg font-bold">{bid.contractor || "Unknown"}</h3>
                        <p className="text-xs text-muted-foreground flex items-center gap-1"><MapPin className="w-3 h-3" />{bid.contractor_location || "N/A"}</p>
                      </div>
                      {anomaly && anomaly.score > 0.5 && (
                        <Badge className="bg-red-500 text-white">SUSPICIOUS</Badge>
                      )}
                    </div>
                    <div className="space-y-1 mb-3">
                      <div className="text-xl text-zinc-400">Base: {fmtMoney(bid.base_price || 0)}</div>
                      <div className="text-2xl font-bold text-emerald-400">True Cost: {fmtMoney(bid.true_cost || bid.base_price || 0)}</div>
                    </div>
                    {bid.inclusions?.length > 0 && (
                      <div className="mb-2">
                        <p className="text-xs font-semibold text-emerald-400 mb-1">Inclusions</p>
                        {bid.inclusions.map((inc: string, j: number) => (
                          <div key={j} className="flex items-start gap-1 text-xs text-muted-foreground"><CheckCircle2 className="w-3 h-3 text-emerald-400 mt-0.5 shrink-0" />{inc}</div>
                        ))}
                      </div>
                    )}
                    {bid.exclusions?.length > 0 && (
                      <div className="mb-2">
                        <p className="text-xs font-semibold text-red-400 mb-1">Exclusions</p>
                        {bid.exclusions.map((exc: string, j: number) => (
                          <div key={j} className="flex items-start gap-1 text-xs text-muted-foreground"><X className="w-3 h-3 text-red-400 mt-0.5 shrink-0" />{exc}</div>
                        ))}
                      </div>
                    )}
                    {anomaly && anomaly.reasons?.length > 0 && (
                      <div className="mt-2 p-2 rounded border border-red-500/20 bg-red-500/5">
                        <p className="text-xs font-semibold text-red-400 mb-1">Anomaly Score: {anomaly.score.toFixed(2)}</p>
                        {anomaly.reasons.map((r: string, j: number) => <p key={j} className="text-xs text-red-300">• {r}</p>)}
                      </div>
                    )}
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      )}

      {/* Scope Gap Matrix */}
      {scopeItems.length > 0 && (
        <Card className="mb-6 border-zinc-800">
          <CardHeader><CardTitle className="text-sm">Scope Gap Matrix</CardTitle></CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-zinc-800">
                    <th className="text-left p-2 text-muted-foreground">Scope Item</th>
                    {Object.keys(scopeMatrix).map(c => <th key={c} className="p-2 text-center">{c}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {scopeItems.map((item: string, i: number) => (
                    <tr key={i} className="border-b border-zinc-800/50">
                      <td className="p-2 text-muted-foreground">{item}</td>
                      {Object.entries(scopeMatrix).map(([contractor, vals]: [string, any]) => (
                        <td key={contractor} className={`p-2 text-center ${vals[i] ? "" : "bg-red-500/10"}`}>
                          {vals[i] ? <Check className="w-4 h-4 text-emerald-400 mx-auto" /> : <X className="w-4 h-4 text-red-400 mx-auto" />}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* True Cost Ranking */}
      {trueCostRanking.length > 0 && (
        <Card className="mb-6 border-zinc-800">
          <CardHeader><CardTitle className="text-sm flex items-center gap-2"><TrendingDown className="w-4 h-4 text-emerald-400" />True Cost Ranking</CardTitle></CardHeader>
          <CardContent className="space-y-2">
            {trueCostRanking.map((r: any, i: number) => (
              <div key={i} className={`flex items-center gap-3 p-2 rounded-lg ${r.rank === 1 ? "border border-emerald-500/30 bg-emerald-500/5" : ""}`}>
                <Badge className={r.rank === 1 ? "bg-emerald-500 text-emerald-950" : "bg-zinc-800"}>#{r.rank}</Badge>
                <span className="flex-1 font-semibold">{r.contractor}</span>
                <span className="text-lg font-bold text-emerald-400">{fmtMoney(r.true_cost)}</span>
                {r.rank === 1 && <Badge className="bg-emerald-500 text-emerald-950 font-bold">BEST DEAL</Badge>}
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Captive Warnings */}
      {captiveWarnings.length > 0 && (
        <Card className="mb-6 border-red-500/30 bg-red-500/5">
          <CardHeader><CardTitle className="text-sm flex items-center gap-2 text-red-400"><AlertTriangle className="w-4 h-4" />Captive Manufacturer Detected</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {captiveWarnings.map((w, i) => (
              <div key={i} className="flex items-center justify-between">
                <div>
                  <p className="font-semibold">{w.manufacturer}</p>
                  <Badge className="bg-amber-500/20 text-amber-400 border-amber-500/30">{w.status || "Unregistered"}</Badge>
                  <p className="text-xs text-muted-foreground mt-1">{w.action}</p>
                </div>
                <Button size="sm" variant="outline" className="border-amber-500/50 text-amber-400" onClick={() => handleRegisterCaptive(w.manufacturer)}>
                  <ShieldCheck className="w-4 h-4 mr-1" />Register Now
                </Button>
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Sub Finder Panel */}
      <Card className="mb-6 border-zinc-800">
        <CardHeader>
          <CardTitle className="text-sm flex items-center gap-2"><Building2 className="w-4 h-4 text-indigo-400" />Find Subs for Missing Trades</CardTitle>
        </CardHeader>
        <CardContent>
          <Button variant="outline" size="sm" onClick={() => setShowSubFinder(!showSubFinder)} className="mb-3">
            {showSubFinder ? "Hide" : "Show"} Sub Finder
          </Button>
          {showSubFinder && (
            <div className="space-y-4">
              {/* CSI Coverage Grid */}
              {csiCoverage.length > 0 && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  {csiCoverage.map((c, i) => (
                    <div key={i} className={`p-2 rounded-lg border text-xs ${statusColor(c.status)}`}>
                      <div className="font-bold">{c.division || CSI_DIVISIONS[i]?.div}</div>
                      <div className="text-muted-foreground truncate">{(c.name || CSI_DIVISIONS[i]?.name || "").replace(/^(Div \d+\s*-\s*)/, "")}</div>
                      <div className="mt-1">Requests: {c.requests_sent || 0} | Bids: {c.bids_received || 0}</div>
                      {(c.requests_sent || 0) < 3 && (
                        <Button size="sm" variant="ghost" className="mt-1 h-6 text-xs px-2" onClick={() => handleSubSearch(CSI_DIVISIONS[i]?.trade || "")}>
                          Find Subs
                        </Button>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {/* Sub Search Results */}
              {subSearchResults.length > 0 && (
                <div className="space-y-2">
                  <p className="text-sm font-semibold">Matching Subs ({subSearchResults.length}):</p>
                  {subSearchResults.map((sub, i) => (
                    <div key={i} className="flex items-center gap-3 p-2 rounded-lg border border-zinc-800">
                      <input type="checkbox" checked={selectedSubIds.includes(sub.id)} onChange={() => toggleSubSelect(sub.id)} className="w-4 h-4 accent-emerald-500" />
                      <div className="flex-1">
                        <p className="font-semibold text-sm">{sub.name}</p>
                        <p className="text-xs text-muted-foreground">{sub.city}, {sub.state} {sub.zip} • ⭐{sub.rating}</p>
                        <p className="text-xs text-muted-foreground">{sub.phone} • {sub.email}</p>
                      </div>
                    </div>
                  ))}
                  {selectedSubIds.length > 0 && (
                    <Button onClick={handleSendBidRequests} className="bg-indigo-500 hover:bg-indigo-400 text-white">
                      <Send className="w-4 h-4 mr-2" />Send {selectedSubIds.length} Bid Request(s)
                    </Button>
                  )}
                </div>
              )}
              {searching && <p className="text-xs text-muted-foreground">Searching...</p>}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Sub Directory Section */}
      <Card className="mb-6 border-zinc-800">
        <CardHeader>
          <CardTitle className="text-sm flex items-center gap-2"><Users className="w-4 h-4 text-blue-400" />Sub Directory</CardTitle>
          <CardDescription>Browse all subcontractors in the directory — searchable, filterable, bulk import</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-3 mb-4">
            <Button variant="outline" size="sm" onClick={() => { setShowSubDir(!showSubDir); if (!showSubDir) handleSubDirSearch(); }}>
              {showSubDir ? "Hide" : "Show"} Directory
            </Button>
            <Input
              placeholder="Search by name or trade..."
              value={subDirSearch}
              onChange={e => setSubDirSearch(e.target.value)}
              className="max-w-xs"
            />
            <Dialog open={showBulkImport} onOpenChange={(open) => { setShowBulkImport(open); if (!open) { setCsvText(""); setImportResults(null); } }}>
                <Button variant="outline" size="sm" className="border-indigo-500/30 text-indigo-400 hover:bg-indigo-500/10" onClick={() => setShowBulkImport(true)}>
                  <Plus className="w-4 h-4 mr-1" />Bulk Import
                </Button>
              <DialogContent className="sm:max-w-lg">
                <DialogHeader>
                  <DialogTitle>Bulk Import Subs</DialogTitle>
                  <DialogDescription>
                    Paste CSV data with columns: name, trade, city, state, zip, phone, email, rating, notes
                  </DialogDescription>
                </DialogHeader>
                <div className="space-y-4">
                  <Textarea
                    rows={10}
                    value={csvText}
                    onChange={e => setCsvText(e.target.value)}
                    placeholder={`name,trade,city,state,zip,phone,email,rating,notes\nABC Electric,Div 08 - Openings,New York,NY,10001,212-555-0101,abc@test.com,4.5,Great sub`}
                    className="font-mono text-xs"
                  />
                  <Button
                    onClick={handleBulkImport}
                    disabled={importing || !csvText.trim()}
                    className="bg-indigo-500 hover:bg-indigo-400 text-white"
                  >
                    {importing ? <RefreshCw className="w-4 h-4 mr-2 animate-spin" /> : <Upload className="w-4 h-4 mr-2" />}
                    {importing ? "Importing..." : "Import"}
                  </Button>
                  {importResults && (
                    <div className={`p-3 rounded-lg border text-sm ${importResults.ok ? "border-emerald-500/30 bg-emerald-500/5 text-emerald-400" : "border-red-500/30 bg-red-500/5 text-red-400"}`}>
                      <p className="font-semibold">
                        {importResults.ok
                          ? `✅ ${importResults.imported} sub(s) imported successfully`
                          : `❌ Import failed`}
                      </p>
                      {importResults.errors && importResults.errors.length > 0 && (
                        <div className="mt-2 text-xs space-y-1 max-h-32 overflow-y-auto">
                          {importResults.errors.map((e: any, idx: number) => (
                            <p key={idx}>• {typeof e === "string" ? e : JSON.stringify(e)}</p>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </DialogContent>
            </Dialog>
          </div>

          {showSubDir && (
            <>
              {subDirLoading ? (
                <p className="text-xs text-muted-foreground">Loading directory...</p>
              ) : filteredSubDir.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-zinc-800">
                        <th className="text-left p-2 text-muted-foreground">Name</th>
                        <th className="text-left p-2 text-muted-foreground">Trade</th>
                        <th className="text-left p-2 text-muted-foreground">City</th>
                        <th className="text-center p-2 text-muted-foreground">Rating</th>
                        <th className="text-center p-2 text-muted-foreground">Availability</th>
                        <th className="text-center p-2 text-muted-foreground">Jobs</th>
                        <th className="text-center p-2 text-muted-foreground">On-Time %</th>
                        <th className="text-center p-2 text-muted-foreground">Budget Acc.</th>
                      </tr>
                    </thead>
                    <tbody>
                      {filteredSubDir.map((sub, i) => (
                        <tr key={i} className="border-b border-zinc-800/50 hover:bg-zinc-800/30">
                          <td className="p-2 font-semibold">{sub.name || "—"}</td>
                          <td className="p-2 text-muted-foreground">{sub.trade || "—"}</td>
                          <td className="p-2 text-muted-foreground">{sub.city || "—"}</td>
                          <td className="p-2 text-center"><StarRating rating={sub.rating || 0} /></td>
                          <td className="p-2 text-center">
                            <Badge className={
                              sub.availability === "available" ? "bg-emerald-500/20 text-emerald-400" :
                              sub.availability === "limited" ? "bg-amber-500/20 text-amber-400" :
                              "bg-red-500/20 text-red-400"
                            }>
                              {sub.availability || "unknown"}
                            </Badge>
                          </td>
                          <td className="p-2 text-center">{sub.jobs_completed ?? "—"}</td>
                          <td className="p-2 text-center">{sub.on_time_pct != null ? `${sub.on_time_pct}%` : "—"}</td>
                          <td className="p-2 text-center">{sub.budget_accuracy_pct != null ? `${sub.budget_accuracy_pct}%` : "—"}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="text-xs text-muted-foreground">No subs found. Click "Show Directory" to load.</p>
              )}
            </>
          )}
        </CardContent>
      </Card>

      {/* Bid Request Tracking */}
      {bidRequests.length > 0 && (
        <Card className="mb-6 border-zinc-800">
          <CardHeader><CardTitle className="text-sm flex items-center gap-2"><Clock className="w-4 h-4" />Bid Request Tracking</CardTitle></CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead><tr className="border-b border-zinc-800">
                  <th className="text-left p-2">Sub</th><th className="text-left p-2">Trade</th>
                  <th className="text-left p-2">Status</th><th className="text-left p-2">Sent</th><th className="text-left p-2">Responded</th>
                </tr></thead>
                <tbody>
                  {bidRequests.map((req, i) => (
                    <tr key={i} className="border-b border-zinc-800/50">
                      <td className="p-2">{req.sub_name || "Unknown"}</td>
                      <td className="p-2 text-muted-foreground">{req.trade}</td>
                      <td className="p-2">
                        <Badge className={req.status === "responded" ? "bg-emerald-500/20 text-emerald-400" : req.status === "sent" ? "bg-blue-500/20 text-blue-400" : req.status === "declined" ? "bg-red-500/20 text-red-400" : "bg-amber-500/20 text-amber-400"}>
                          {req.status || "pending"}
                        </Badge>
                      </td>
                      <td className="p-2 text-muted-foreground">{req.sent_at?.slice(0, 10) || "—"}</td>
                      <td className="p-2 text-muted-foreground">{req.responded_at?.slice(0, 10) || "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Contract Generation — Enhanced Preview */}
      <Card className="mb-6 border-zinc-800">
        <CardHeader><CardTitle className="text-sm flex items-center gap-2"><GitCompare className="w-4 h-4 text-emerald-400" />Contract Generation</CardTitle></CardHeader>
        <CardContent>
          <Button onClick={handleGenerateContract} disabled={!comparison} className="bg-emerald-500 hover:bg-emerald-400 text-emerald-950 font-semibold">
            <GitCompare className="w-4 h-4 mr-2" />Generate Contract
          </Button>
          {showContract && contractData && (
            <div className="mt-4 p-4 rounded-lg border border-emerald-500/30 bg-emerald-500/5 space-y-4">
              {/* Contract Header */}
              <div className="border-b border-emerald-500/20 pb-3">
                <h3 className="text-lg font-bold text-emerald-400 mb-2">📋 Contract Preview</h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
                  <div><span className="text-muted-foreground">Project:</span> <span className="font-semibold">{selectedProject}</span></div>
                  <div><span className="text-muted-foreground">Contractor:</span> <span className="font-semibold">{contractData.recommended_award || "N/A"}</span></div>
                  <div><span className="text-muted-foreground">Trade:</span> <span className="font-semibold">{selectedTrade}</span></div>
                  <div><span className="text-muted-foreground">Date:</span> <span className="font-semibold">{new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" })}</span></div>
                </div>
              </div>

              {/* Price Breakdown */}
              <div className="border-b border-emerald-500/20 pb-3">
                <p className="text-xs font-semibold text-emerald-400 mb-2">💰 Price Breakdown</p>
                <div className="space-y-1 text-sm">
                  <div className="flex justify-between"><span className="text-muted-foreground">Base Price</span><span>{fmtMoney(contractData.base_price || contractData.ntp_price || 0)}</span></div>
                  <div className="flex justify-between"><span className="text-muted-foreground">Transport / Freight</span><span>{fmtMoney(contractData.transport_cost || Math.round((contractData.ntp_price || 0) * 0.05))}</span></div>
                  <div className="flex justify-between"><span className="text-muted-foreground">Tax</span><span>{fmtMoney(contractData.tax || Math.round((contractData.ntp_price || 0) * 0.08))}</span></div>
                  <div className="flex justify-between border-t border-emerald-500/20 pt-1"><span className="font-semibold">True Cost</span><span className="text-lg font-bold text-emerald-400">{fmtMoney(contractData.ntp_price || 0)}</span></div>
                </div>
              </div>

              {/* Scope Items Checklist */}
              {contractData.scope_items?.length > 0 && (
                <div className="border-b border-emerald-500/20 pb-3">
                  <p className="text-xs font-semibold text-emerald-400 mb-2">📋 Scope Items</p>
                  <div className="space-y-1">
                    {contractData.scope_items.map((item: string, i: number) => (
                      <div key={i} className="flex items-start gap-2 text-xs">
                        <CheckCircle2 className="w-3 h-3 text-emerald-400 mt-0.5 shrink-0" />
                        <span>{item}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Inclusions */}
              {contractData.inclusions?.length > 0 && (
                <div className="border-b border-emerald-500/20 pb-3">
                  <p className="text-xs font-semibold text-emerald-400 mb-1">✅ Inclusions</p>
                  <div className="space-y-1">
                    {contractData.inclusions.map((inc: string, i: number) => (
                      <div key={i} className="flex items-start gap-1 text-xs text-muted-foreground"><CheckCircle2 className="w-3 h-3 text-emerald-400 mt-0.5 shrink-0" />{inc}</div>
                    ))}
                  </div>
                </div>
              )}

              {/* Exclusions */}
              {contractData.exclusions?.length > 0 && (
                <div className="border-b border-emerald-500/20 pb-3">
                  <p className="text-xs font-semibold text-red-400 mb-1">❌ Exclusions</p>
                  <div className="space-y-1">
                    {contractData.exclusions.map((exc: string, i: number) => (
                      <div key={i} className="flex items-start gap-1 text-xs text-muted-foreground"><X className="w-3 h-3 text-red-400 mt-0.5 shrink-0" />{exc}</div>
                    ))}
                  </div>
                </div>
              )}

              {/* GC Buys */}
              {contractData.gc_buys?.length > 0 && (
                <div className="border-b border-emerald-500/20 pb-3">
                  <p className="text-xs font-semibold text-amber-400 mb-1">🏗️ GC Buys (purchase directly to avoid markup)</p>
                  <ul className="text-xs text-muted-foreground space-y-1">
                    {contractData.gc_buys.map((g: string, i: number) => <li key={i}>• {g}</li>)}
                  </ul>
                </div>
              )}

              {/* Allowances */}
              {contractData.allowances?.length > 0 && (
                <div className="border-b border-emerald-500/20 pb-3">
                  <p className="text-xs font-semibold text-amber-400 mb-1">💰 Allowances</p>
                  <div className="space-y-1">
                    {contractData.allowances.map((a: any, i: number) => (
                      <p key={i} className="text-xs text-muted-foreground">• {a.item || a.name}: {fmtMoney(a.amount)} {a.not_to_exceed ? "(not-to-exceed)" : ""}</p>
                    ))}
                  </div>
                </div>
              )}

              {/* Action Buttons */}
              <div className="flex flex-wrap gap-2 pt-1">
                <Button
                  size="sm"
                  variant="outline"
                  className="border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10"
                  onClick={() => {
                    const blob = new Blob([JSON.stringify(contractData, null, 2)], { type: "application/json" });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement("a");
                    a.href = url;
                    a.download = `contract-${selectedProject.replace(/[^a-zA-Z0-9]/g, "-")}.json`;
                    a.click();
                    URL.revokeObjectURL(url);
                  }}
                >
                  <Download className="w-4 h-4 mr-1" />Download Contract (JSON)
                </Button>
                <Button
                  size="sm"
                  className="bg-emerald-500 hover:bg-emerald-400 text-emerald-950 font-semibold"
                  onClick={handleAddToProposal}
                >
                  <FileText className="w-4 h-4 mr-1" />Add to Proposal
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Proposal Success Toast */}
      <Dialog open={showProposalSuccess} onOpenChange={setShowProposalSuccess}>
        <DialogContent className="sm:max-w-md">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2 text-emerald-400">
              <CheckCircle2 className="w-5 h-5" /> Proposal Added Successfully
            </DialogTitle>
          </DialogHeader>
          {proposalContract && (
            <div className="space-y-3 text-sm">
              <div className="p-3 rounded-lg border border-emerald-500/30 bg-emerald-500/5">
                <p className="font-semibold text-emerald-400">Contract Summary</p>
                <p className="text-muted-foreground mt-1">{proposalContract.summary || JSON.stringify(proposalContract).slice(0, 200)}</p>
              </div>
              {proposalContract.contractor_name && (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  <div><span className="text-muted-foreground">Contractor:</span> <span className="font-semibold">{proposalContract.contractor_name}</span></div>
                  <div><span className="text-muted-foreground">Trade:</span> <span className="font-semibold">{proposalContract.trade || selectedTrade}</span></div>
                  <div><span className="text-muted-foreground">Base Price:</span> <span className="font-semibold">{fmtMoney(proposalContract.base_price || 0)}</span></div>
                  <div><span className="text-muted-foreground">True Cost:</span> <span className="font-semibold text-emerald-400">{fmtMoney(proposalContract.true_cost || 0)}</span></div>
                </div>
              )}
            </div>
          )}
        </DialogContent>
      </Dialog>

      {/* Sub Recommendation Panel */}
      {comparison && tradeBids.length > 0 && (
        <Card className="mb-6 border-zinc-800">
          <CardHeader>
            <CardTitle className="text-sm flex items-center gap-2"><Star className="w-4 h-4 text-amber-400" />Recommended Subs for {selectedTrade}</CardTitle>
            <CardDescription>Top-rated subcontractors for this trade — sorted by rating and performance</CardDescription>
          </CardHeader>
          <CardContent>
            <Button
              variant="outline"
              size="sm"
              onClick={() => { if (!showRecommended) handleFetchRecommendedSubs(); else setShowRecommended(!showRecommended); }}
              className="mb-3"
            >
              {showRecommended ? "Hide" : "Show"} Recommended Subs
            </Button>
            {showRecommended && (
              <>
                {recSubsLoading ? (
                  <p className="text-xs text-muted-foreground">Loading recommendations...</p>
                ) : recommendedSubs.length > 0 ? (
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                    {recommendedSubs.map((sub, i) => (
                      <div key={i} className="p-3 rounded-lg border border-zinc-800 hover:border-amber-500/30 transition">
                        <div className="flex items-start justify-between mb-2">
                          <div>
                            <p className="font-semibold text-sm">{sub.name}</p>
                            <p className="text-xs text-muted-foreground">{sub.city}, {sub.state}</p>
                          </div>
                          <StarRating rating={sub.rating || 0} />
                        </div>
                        <div className="grid grid-cols-3 gap-1 text-xs mb-2">
                          <div className="text-center">
                            <p className="text-muted-foreground">Jobs</p>
                            <p className="font-semibold">{sub.jobs_completed ?? "—"}</p>
                          </div>
                          <div className="text-center">
                            <p className="text-muted-foreground">On-Time</p>
                            <p className="font-semibold text-emerald-400">{sub.on_time_pct != null ? `${sub.on_time_pct}%` : "—"}</p>
                          </div>
                          <div className="text-center">
                            <p className="text-muted-foreground">Budget</p>
                            <p className="font-semibold text-emerald-400">{sub.budget_accuracy_pct != null ? `${sub.budget_accuracy_pct}%` : "—"}</p>
                          </div>
                        </div>
                        <div className="flex items-center justify-between">
                          <Badge className={
                            sub.availability === "available" ? "bg-emerald-500/20 text-emerald-400" :
                            sub.availability === "limited" ? "bg-amber-500/20 text-amber-400" :
                            "bg-red-500/20 text-red-400"
                          }>
                            {sub.availability || "unknown"}
                          </Badge>
                          <Button
                            size="sm"
                            variant="ghost"
                            className="text-xs text-indigo-400 hover:text-indigo-300"
                            onClick={() => handleSendBidRequestToSub(sub.id)}
                          >
                            <Send className="w-3 h-3 mr-1" />Send Bid Request
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-xs text-muted-foreground">No subs found for this trade.</p>
                )}
              </>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}