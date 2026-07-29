import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
import { ArrowLeft, Upload, Loader2, FileText, AlertTriangle, CheckCircle2 } from "lucide-react";

/* ═══════════════════════════════════════════════════════════════
   PLAN ANALYSIS RESULT TYPES
   ═══════════════════════════════════════════════════════════════ */
interface PlanSummary {
  totalSF: number;
  doorCount: number;
  wallTypes: string[];
}

interface CSIDivision {
  div: string;
  name: string;
  estimatedCost: number;
}

interface RedFlag {
  severity: "high" | "medium" | "low";
  issue: string;
}

interface PlanAnalysis {
  summary: PlanSummary;
  divisions: CSIDivision[];
  red_flags: RedFlag[];
}

/* ═══════════════════════════════════════════════════════════════
   PLAN READER PAGE
   ═══════════════════════════════════════════════════════════════ */
export default function PlanReader({
  onBack,
  onProposals,
}: {
  onBack: () => void;
  onProposals?: () => void;
}) {
  const [planText, setPlanText] = useState("");
  const [analyzing, setAnalyzing] = useState(false);
  const [analysis, setAnalysis] = useState<PlanAnalysis | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);

  const handleAnalyze = async () => {
    if (!planText.trim()) return;
    setAnalyzing(true);
    setError(null);
    setAnalysis(null);
    try {
      const r = await fetch("/api/plan/upload", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: planText.trim() }),
      });
      if (!r.ok) throw new Error(`Server returned ${r.status}`);
      const data = await r.json();
      if (!data.ok) throw new Error(data.error || "Analysis failed");
      setAnalysis(data.analysis);
    } catch (e: any) {
      setError(e.message || "Failed to analyze plan. Please try again.");
    }
    setAnalyzing(false);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragging(false);
    // PDF extraction is text-based for now — we show the upload zone
    // as a visual cue. Actual PDF parsing will be handled server-side.
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      // For now, we just show a message; real PDF parsing is server-side
      setPlanText((prev) => prev + `\n[Dropped file: ${files[0].name} — PDF extraction will process this server-side]`);
    }
  };

  const severityConfig: Record<string, { color: string; label: string }> = {
    high: { color: "bg-red-500/20 text-red-400 border-red-500/30", label: "High" },
    medium: { color: "bg-orange-500/20 text-orange-400 border-orange-500/30", label: "Medium" },
    low: { color: "bg-blue-500/20 text-blue-400 border-blue-500/30", label: "Low" },
  };

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* ── Header ── */}
      <header className="border-b border-zinc-800/50 glass sticky top-0 z-50">
        <div className="max-w-5xl mx-auto px-6 py-4 flex items-center gap-4">
          <Button variant="ghost" size="icon" onClick={onBack} className="text-muted-foreground hover:text-white">
            <ArrowLeft className="w-5 h-5" />
          </Button>
          <div>
            <h1 className="text-xl font-bold flex items-center gap-2">
              <FileText className="w-5 h-5 text-indigo-400" />
              <span className="gradient-text">Plan Reader</span>
            </h1>
            <p className="text-xs text-muted-foreground">Upload construction plans and extract actionable intelligence</p>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-6 py-8">
        {/* ── Upload Zone ── */}
        <Card className="glass border-zinc-800 mb-8">
          <CardContent className="p-8">
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              className={cn(
                "border-2 border-dashed rounded-xl p-10 text-center transition-all cursor-pointer",
                dragging
                  ? "border-emerald-500 bg-emerald-500/5"
                  : "border-zinc-700 hover:border-zinc-600 hover:bg-zinc-900/30"
              )}
            >
              <div className="w-16 h-16 rounded-full bg-zinc-800/50 flex items-center justify-center mx-auto mb-4">
                <Upload className={cn("w-8 h-8", dragging ? "text-emerald-400" : "text-zinc-500")} />
              </div>
              <h3 className="text-lg font-semibold mb-2">
                {dragging ? "Drop your plan here" : "Drag & drop your plan here"}
              </h3>
              <p className="text-sm text-muted-foreground mb-4">
                Upload PDF plans or paste extracted text below
              </p>
              <div className="max-w-lg mx-auto space-y-3">
                <Textarea
                  placeholder="Paste extracted plan text here..."
                  value={planText}
                  onChange={(e) => setPlanText(e.target.value)}
                  className="min-h-[120px] bg-zinc-900/50 border-zinc-800 focus:border-indigo-500/50 text-sm"
                />
                <Button
                  onClick={handleAnalyze}
                  disabled={!planText.trim() || analyzing}
                  className={cn(
                    "w-full bg-gradient-to-r from-indigo-500 to-violet-600 hover:from-indigo-400 hover:to-violet-500 text-white font-semibold",
                    analyzing && "opacity-80"
                  )}
                  size="lg"
                >
                  {analyzing ? (
                    <>
                      <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                      Analyzing Plan...
                    </>
                  ) : (
                    <>
                      <Upload className="w-4 h-4 mr-2" />
                      Analyze Plan
                    </>
                  )}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* ── Error State ── */}
        {error && (
          <Card className="glass border-red-500/30 bg-red-500/5 mb-8">
            <CardContent className="p-5 flex items-start gap-3">
              <AlertTriangle className="w-5 h-5 text-red-400 flex-shrink-0 mt-0.5" />
              <div>
                <h4 className="text-sm font-semibold text-red-400">Analysis Failed</h4>
                <p className="text-sm text-muted-foreground mt-1">{error}</p>
                <Button
                  variant="outline"
                  size="sm"
                  className="mt-3 border-zinc-700"
                  onClick={() => setError(null)}
                >
                  Dismiss
                </Button>
              </div>
            </CardContent>
          </Card>
        )}

        {/* ── Results Section ── */}
        {analysis && (
          <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
            {/* Summary Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <Card className="glass border-indigo-500/10 hover:border-indigo-500/30 transition-colors">
                <CardContent className="p-5 text-center">
                  <div className="text-xs text-muted-foreground font-mono uppercase tracking-wider mb-2">Total SF</div>
                  <div className="text-3xl font-bold font-mono text-indigo-400">
                    {analysis.summary.totalSF.toLocaleString()}
                  </div>
                </CardContent>
              </Card>
              <Card className="glass border-indigo-500/10 hover:border-indigo-500/30 transition-colors">
                <CardContent className="p-5 text-center">
                  <div className="text-xs text-muted-foreground font-mono uppercase tracking-wider mb-2">Door Count</div>
                  <div className="text-3xl font-bold font-mono text-indigo-400">
                    {analysis.summary.doorCount}
                  </div>
                </CardContent>
              </Card>
              <Card className="glass border-indigo-500/10 hover:border-indigo-500/30 transition-colors">
                <CardContent className="p-5 text-center">
                  <div className="text-xs text-muted-foreground font-mono uppercase tracking-wider mb-2">Wall Types</div>
                  <div className="text-sm font-medium text-indigo-400">
                    {analysis.summary.wallTypes.length > 0
                      ? analysis.summary.wallTypes.join(", ")
                      : "Not specified"}
                  </div>
                </CardContent>
              </Card>
            </div>

            {/* CSI Divisions Table */}
            <Card className="glass border-zinc-800">
              <CardHeader>
                <CardTitle className="text-sm font-mono uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                  <FileText className="w-4 h-4 text-indigo-400" />
                  CSI Divisions
                </CardTitle>
                <CardDescription>Estimated costs by construction division</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="overflow-x-auto">
                  <table className="w-full text-sm">
                    <thead>
                      <tr className="border-b border-zinc-800">
                        <th className="text-left text-xs text-muted-foreground font-mono uppercase tracking-wider py-2 pr-4">Div</th>
                        <th className="text-left text-xs text-muted-foreground font-mono uppercase tracking-wider py-2 pr-4">Name</th>
                        <th className="text-right text-xs text-muted-foreground font-mono uppercase tracking-wider py-2">Est. Cost</th>
                      </tr>
                    </thead>
                    <tbody>
                      {analysis.divisions.map((div) => (
                        <tr key={div.div} className="border-b border-zinc-800/50 last:border-0">
                          <td className="py-2.5 pr-4 font-mono text-xs text-muted-foreground">{div.div}</td>
                          <td className="py-2.5 pr-4">{div.name}</td>
                          <td className="py-2.5 text-right font-mono text-emerald-400">
                            ${div.estimatedCost.toLocaleString()}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </CardContent>
            </Card>

            {/* Red Flags */}
            {analysis.red_flags.length > 0 && (
              <Card className="glass border-zinc-800">
                <CardHeader>
                  <CardTitle className="text-sm font-mono uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-red-400" />
                    Red Flags ({analysis.red_flags.length})
                  </CardTitle>
                  <CardDescription>Items requiring attention before proceeding</CardDescription>
                </CardHeader>
                <CardContent className="space-y-3">
                  {analysis.red_flags.map((flag, i) => {
                    const cfg = severityConfig[flag.severity] || severityConfig.low;
                    return (
                      <div key={i} className="flex items-start gap-3 p-3 rounded-lg bg-zinc-900/30 border border-zinc-800">
                        <Badge variant="outline" className={cn("text-[10px] px-1.5 py-0 flex-shrink-0 mt-0.5", cfg.color)}>
                          {cfg.label}
                        </Badge>
                        <span className="text-sm text-muted-foreground">{flag.issue}</span>
                      </div>
                    );
                  })}
                </CardContent>
              </Card>
            )}

            {/* No Red Flags */}
            {analysis.red_flags.length === 0 && (
              <Card className="glass border-emerald-500/10 bg-emerald-500/5">
                <CardContent className="p-5 flex items-center gap-3">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0" />
                  <span className="text-sm text-emerald-400 font-medium">No red flags found — plan looks clean</span>
                </CardContent>
              </Card>
            )}

            {/* Create Proposal CTA */}
            <div className="text-center pt-4">
              <Button
                size="lg"
                className="bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950 font-semibold shadow-lg shadow-emerald-500/20"
                onClick={onProposals}
              >
                <FileText className="w-4 h-4 mr-2" />
                Create Proposal
              </Button>
              <p className="text-xs text-muted-foreground mt-3">
                Send this analysis to the Proposal Engine to generate a bid
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}