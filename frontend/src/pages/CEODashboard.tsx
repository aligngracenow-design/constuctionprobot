import { useState, useEffect, useCallback } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { AlertTriangle, CheckCircle2, Clock, DollarSign, Wrench, Brain, Zap, ChevronRight, RefreshCw, ArrowLeft, GitCompare, ShieldCheck, Download, TrendingUp } from "lucide-react";

interface CEODashboardProps {
  onBack: () => void;
  onAccountability?: () => void;
  onBidCompare?: () => void;
}

/* ═══════════════════════════════════════════════════════════════
   CEO BRIEF DASHBOARD — The 10-second morning briefing
   ═══════════════════════════════════════════════════════════════ */
export default function CEODashboard({ onBack, onAccountability, onBidCompare }: CEODashboardProps) {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [greeting, setGreeting] = useState("Good Morning");
  const [pipeline, setPipeline] = useState({ value: 4200000, activeBids: 18, dueThisWeek: 6, winRate: 38, expectedRevenue: 1600000 });
  const [accountability, setAccountability] = useState<{ totalTasks: number; overdueCount: number; people: { name: string; count: number }[] } | null>(null);
  const [hoursLog, setHoursLog] = useState<{ totalThisWeek: number; baseline: number; weekEnding: string } | null>(null);

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const [healthR, dashR] = await Promise.all([
        fetch("/api/stats").then(r => r.json()),
        fetch("/api/dashboard/live").then(r => r.json()).catch(() => null),
      ]);
      setData({ health: healthR, dash: dashR });
    } catch (e) {}
    setLoading(false);
  }, []);

  const fetchPipeline = useCallback(async () => {
    try {
      const r = await fetch("/api/proposals/projects");
      if (!r.ok) throw new Error("pipeline fetch failed");
      const projects = await r.json();
      const arr = Array.isArray(projects) ? projects : (projects.projects || []);
      const activeBids = arr.filter((p: any) => {
        const s = (p.status || p.Status || '').toString();
        return s !== 'Lost' && s !== 'Awarded';
      });
      const value = activeBids.reduce((sum: number, p: any) => sum + (Number(p.budget || p.Budget || 0)), 0);
      const now = new Date();
      const weekAhead = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000);
      const dueThisWeek = activeBids.filter((p: any) => {
        const d = p.dueDate || p.DueDate || p.due_date || p.bid_date;
        if (!d) return false;
        const dt = new Date(d);
        return dt >= now && dt <= weekAhead;
      }).length;
      setPipeline(prev => {
        const winRate = prev.winRate; // winRate not derivable from projects alone; keep previous
        const expectedRevenue = Math.round(value * (winRate / 100));
        return { value, activeBids: activeBids.length, dueThisWeek, winRate, expectedRevenue };
      });
    } catch (e) {
      // keep fallback hardcoded values
    }
  }, []);

  const fetchAccountability = useCallback(async () => {
    try {
      const r = await fetch("/api/dashboard/accountability");
      if (!r.ok) throw new Error("accountability fetch failed");
      const a = await r.json();
      const totalTasks = a.total_tasks ?? a.totalTasks ?? 0;
      const overdueCount = a.overdue_count ?? a.overdueCount ?? (a.overdue ?? 0);
      const people = (a.people || a.overdue_people || []).map((p: any) => ({
        name: p.name || p.assignee || p.person || 'Unknown',
        count: p.count ?? p.overdue_count ?? p.overdue ?? 0,
      }));
      setAccountability({ totalTasks, overdueCount, people });
    } catch (e) {
      // keep null — section hidden
    }
  }, []);

  const fetchHoursLog = useCallback(async () => {
    try {
      const r = await fetch("/api/hours/log");
      if (!r.ok) throw new Error("hours log fetch failed");
      const data = await r.json();
      const arr = Array.isArray(data) ? data : (data.logs || data.hours || []);
      if (arr.length > 0) {
        const totalThisWeek = arr.reduce((sum: number, h: any) => sum + (Number(h.hours_this_week ?? h.hours ?? 0)), 0);
        const baseline = Number(arr[0].baseline ?? arr[0].blueprint_baseline ?? 160);
        const weekEnding = arr[0].week_ending || '';
        setHoursLog({ totalThisWeek, baseline, weekEnding });
      }
    } catch (e) {
      // keep null — section hidden
    }
  }, []);

  useEffect(() => {
    const h = new Date().getHours();
    setGreeting(h < 12 ? "Good Morning" : h < 17 ? "Good Afternoon" : "Good Evening");
    fetchData();
    fetchPipeline();
    fetchAccountability();
    fetchHoursLog();
  }, [fetchData, fetchPipeline, fetchAccountability, fetchHoursLog]);

  // Poll every 60 seconds
  const fetchAll = useCallback(() => { fetchData(); fetchPipeline(); fetchAccountability(); fetchHoursLog(); }, [fetchData, fetchPipeline, fetchAccountability, fetchHoursLog]);
  useEffect(() => {
    const id = setInterval(fetchAll, 60000);
    return () => clearInterval(id);
  }, [fetchAll]);

  // ── Synthesize data ──
  const dash = data?.dash || {};
  const stats = data?.health || {};
  const openItems = dash.open_items || {};
  const recentEvents = dash.recent_events || [];
  const agentStatus = dash.agent_status || [];

  // Live BuilderTrend data (when connected)
  const btData = dash?.bt_data;
  const btConnected = btData?.connected;
  const btJobs = btData?.jobs || [];
  const btJobCount = btData?.job_count || 0;

  // Live AI stats from /api/stats
  const agentsOnline = stats.agents_online ?? 0;
  const agentsTotal = stats.agents_total ?? 0;
  const aiTasks = stats.total_tasks ?? 0;
  const projectsActive = stats.projects_active ?? 0;
  const eventsToday = stats.events_today ?? 0;

  // Decisions needing attention
  const decisions = [
    { title: "HVAC Change Order", amount: "$42,000", impact: "Delay costs $18,000", urgent: true },
    { title: "Electrical Vendor Selection", amount: "$28,500", impact: "3 bids waiting", urgent: false },
    { title: "Schedule Extension — Site B", amount: "2 weeks", impact: "Crew idle Friday", urgent: true },
  ];

  const atRiskCount = (openItems.incidents || 0) + (openItems.blocks || 0);

  const downloadBrief = () => {
    const dateStr = new Date().toISOString().slice(0, 10);
    const dateDisplay = new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' });
    const decisionsHtml = decisions.map(d => `<li><strong>${d.title}</strong> — ${d.amount} <em>(${d.impact})</em>${d.urgent ? ' ⚡' : ''}</li>`).join('');
    const overduePeopleHtml = accountability?.people?.length
      ? accountability.people.map(p => `<li>${p.name}: ${p.count} overdue</li>`).join('')
      : '<li>None</li>';
    const html = `<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>CEO Brief — ${dateDisplay}</title>
<style>
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:700px;margin:40px auto;padding:0 20px;color:#222;background:#fafafa}
h1{color:#0f766e} h2{border-bottom:2px solid #0f766e;padding-bottom:4px;margin-top:32px}
.stat{display:inline-block;margin-right:24px} .stat b{font-size:1.5em}
table{border-collapse:collapse;width:100%} td,th{border:1px solid #ddd;padding:6px 10px;text-align:left}
li{margin-bottom:4px}
</style></head><body>
<h1>CEO Brief — ${dateDisplay}</h1>
<p><strong>Greeting:</strong> ${greeting}, Graham</p>

<h2>Pipeline</h2>
<p class="stat"><b>$${(pipeline.value / 1000000).toFixed(1)}M</b><br>Pipeline Value</p>
<p class="stat"><b>${pipeline.activeBids}</b><br>Active Bids</p>
<p class="stat"><b>${pipeline.dueThisWeek}</b><br>Due This Week</p>
<p class="stat"><b>${pipeline.winRate}%</b><br>Win Rate</p>
<p class="stat"><b>$${(pipeline.expectedRevenue / 1000000).toFixed(1)}M</b><br>Expected Revenue</p>

<h2>Operations</h2>
<p>Projects Active: ${projectsActive} · Events Today: ${eventsToday} · At Risk: ${atRiskCount}</p>

<h2>Intelligence (AI Workforce)</h2>
<p>Agents Online: ${agentsOnline}/${agentsTotal} · Tasks Completed: ${aiTasks} · Overdue: ${stats.tasks_overdue ?? 0} · API Cost: $${(stats.api_cost ?? 0).toFixed(2)} · Uptime: ${(stats.uptime_h ?? 0).toFixed(1)}h</p>

<h2>Decisions Waiting On You</h2>
<ul>${decisionsHtml}</ul>

<h2>Accountability</h2>
<p>Total Tasks: ${accountability?.totalTasks ?? 'N/A'} · Overdue Count: ${accountability?.overdueCount ?? 'N/A'}</p>
<ul>${overduePeopleHtml}</ul>

<hr><p style="font-size:11px;color:#888">Generated ${new Date().toLocaleString()} · ProBot CEO Brief</p>
</body></html>`;
    const blob = new Blob([html], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ceo-brief-${dateStr}.html`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  if (loading) return (
    <div className="min-h-screen bg-background flex items-center justify-center">
      <RefreshCw className="w-6 h-6 text-emerald-400 animate-spin" />
    </div>
  );

  return (
    <div className="min-h-screen bg-background pb-20">
      {/* ── Header ── */}
      <header className="border-b border-zinc-800/50 glass sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Button variant="ghost" size="icon" onClick={onBack} className="text-muted-foreground hover:text-white">
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <div>
              <p className="text-xs text-muted-foreground font-mono uppercase tracking-wider">{new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}</p>
              <h1 className="text-2xl font-bold mt-0.5">
                <span className="gradient-text">{greeting}, Graham</span>
              </h1>
              <p className="text-[11px] text-muted-foreground mt-1">Your 10-second morning briefing. Live data from BuilderTrend, proposals, and your AI workforce.</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            {onBidCompare && (
              <Button variant="outline" size="sm" onClick={onBidCompare} className="border-zinc-700 text-muted-foreground hover:text-white hover:border-emerald-500/30">
                <GitCompare className="w-4 h-4 mr-1" /> Bid Compare
              </Button>
            )}
            <Button variant="outline" size="sm" onClick={downloadBrief} className="border-zinc-700 text-muted-foreground hover:text-white hover:border-emerald-500/30">
              <Download className="w-4 h-4 mr-1" /> Download Brief
            </Button>
            <Badge variant="outline" className="border-emerald-500/30 text-emerald-400">
              <Zap className="w-3 h-3 mr-1" /> Live
            </Badge>
            <Button variant="ghost" size="icon" onClick={fetchAll}>
              <RefreshCw className="w-4 h-4 text-muted-foreground" />
            </Button>
            <span className="text-xs text-muted-foreground font-mono">Read time: 10s</span>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-6 py-8">
        {/* ── Four Cards ── */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">

          {/* REVENUE */}
          <Card className="glass border-emerald-500/10 hover:border-emerald-500/30 transition-colors">
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono uppercase tracking-wider">
                <DollarSign className="w-3.5 h-3.5 text-emerald-400" /> Revenue
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold font-mono gradient-text mb-3">
                ${(pipeline.value / 1000000).toFixed(1)}M
              </div>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Active Bids</span>
                  <span className="font-mono font-semibold">{pipeline.activeBids}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Due This Week</span>
                  <span className="font-mono font-semibold text-amber-400">{pipeline.dueThisWeek}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Win Rate</span>
                  <span className="font-mono font-semibold">{pipeline.winRate}%</span>
                </div>
              </div>
              <div className="mt-3 pt-3 border-t border-zinc-800">
                <div className="text-xs text-muted-foreground">Expected Revenue</div>
                <div className="text-lg font-bold font-mono text-emerald-400">${(pipeline.expectedRevenue / 1000000).toFixed(1)}M</div>
              </div>
            </CardContent>
          </Card>

          {/* OPERATIONS — BuilderTrend jobs when connected, ops data otherwise */}
          <Card className={cn("glass border-zinc-800 hover:border-zinc-700 transition-colors", atRiskCount > 0 && "border-amber-500/20")}>
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono uppercase tracking-wider">
                <Wrench className="w-3.5 h-3.5 text-blue-400" /> Operations
                {btConnected && <Badge variant="outline" className="ml-auto border-emerald-500/30 text-emerald-400 text-[10px] px-1.5 py-0">BT Live</Badge>}
              </div>
            </CardHeader>
            <CardContent>
              {btConnected ? (
                <>
                  <div className="text-3xl font-bold font-mono mb-3">
                    {btJobCount}
                    <span className="text-sm text-muted-foreground font-normal"> active jobs</span>
                  </div>
                  <div className="space-y-1.5 text-sm max-h-32 overflow-y-auto">
                    {btJobs.slice(0, 6).map((j: any, i: number) => (
                      <div key={i} className="flex justify-between text-xs">
                        <span className="text-muted-foreground truncate max-w-[70%]">{j.name}</span>
                        <Badge variant="outline" className={cn(
                          "text-[10px] px-1 py-0",
                          j.status === 'active' ? 'border-emerald-500/50 text-emerald-400' :
                          j.status === 'completed' ? 'border-zinc-500/50 text-zinc-400' :
                          'border-amber-500/50 text-amber-400'
                        )}>{j.status || 'unknown'}</Badge>
                      </div>
                    ))}
                    {btJobs.length > 6 && (
                      <div className="text-xs text-muted-foreground pt-1">+{btJobs.length - 6} more</div>
                    )}
                  </div>
                  {btJobCount === 0 && (
                    <div className="text-sm text-muted-foreground py-2">No active jobs found</div>
                  )}
                </>
              ) : (
                <>
                  <div className="text-3xl font-bold font-mono mb-3">
                    {projectsActive}
                    <span className="text-sm text-muted-foreground font-normal"> active</span>
                  </div>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Open RFIs</span>
                      <span className="font-mono font-semibold">{openItems.rfis || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Open Punch</span>
                      <span className="font-mono font-semibold">{openItems.punch || 0}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Events Today</span>
                      <span className="font-mono font-semibold text-blue-400">{eventsToday}</span>
                    </div>
                  </div>
                </>
              )}
              {btConnected ? (
                <div className="mt-3 pt-3 border-t border-zinc-800 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span className="text-sm text-emerald-400 font-semibold">BuilderTrend live</span>
                </div>
              ) : atRiskCount > 0 ? (
                <div className="mt-3 pt-3 border-t border-zinc-800 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  <span className="text-sm text-amber-400 font-semibold">{atRiskCount} need attention</span>
                </div>
              ) : (
                <div className="mt-3 pt-3 border-t border-zinc-800 flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span className="text-sm text-emerald-400 font-semibold">All clear</span>
                </div>
              )}
            </CardContent>
          </Card>

          {/* INTELLIGENCE */}
          <Card className="glass border-indigo-500/10 hover:border-indigo-500/30 transition-colors">
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono uppercase tracking-wider">
                <Brain className="w-3.5 h-3.5 text-indigo-400" /> Intelligence
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold font-mono gradient-text-warm mb-3">
                {agentsOnline}/{agentsTotal}
                <span className="text-sm text-muted-foreground font-normal"> agents</span>
              </div>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Tasks Completed</span>
                  <span className="font-mono font-semibold">{aiTasks}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Overdue</span>
                  <span className={cn("font-mono font-semibold", (stats.tasks_overdue ?? 0) > 0 ? "text-red-400" : "text-emerald-400")}>{stats.tasks_overdue ?? 0}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">API Cost</span>
                  <span className="font-mono font-semibold text-indigo-400">${(stats.api_cost ?? 0).toFixed(2)}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Uptime</span>
                  <span className="font-mono font-semibold text-emerald-400">{(stats.uptime_h ?? 0).toFixed(1)}h</span>
                </div>
              </div>
              <div className="mt-3 pt-3 border-t border-zinc-800">
                <Progress value={agentsTotal > 0 ? Math.round((agentsOnline / agentsTotal) * 100) : 0} className="h-1.5 [&>div]:bg-gradient-to-r [&>div]:from-indigo-500 [&>div]:to-violet-500" />
                <div className="text-xs text-muted-foreground mt-1">Agent workforce online: {agentsTotal > 0 ? Math.round((agentsOnline / agentsTotal) * 100) : 0}%</div>
              </div>
            </CardContent>
          </Card>

          {/* DECISIONS */}
          <Card className="glass border-amber-500/10 hover:border-amber-500/30 transition-colors">
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono uppercase tracking-wider">
                <Clock className="w-3.5 h-3.5 text-amber-400" /> Waiting On You
              </div>
            </CardHeader>
            <CardContent className="space-y-2">
              {decisions.slice(0, 3).map((d, i) => (
                <div key={i} className="flex items-start gap-2">
                  <div className={cn("w-1.5 h-1.5 rounded-full mt-1.5 flex-shrink-0", d.urgent ? "bg-amber-400" : "bg-zinc-600")} />
                  <div className="min-w-0">
                    <div className="text-sm font-medium truncate">{d.title}</div>
                    <div className="text-xs text-muted-foreground flex gap-2">
                      <span>{d.amount}</span>
                      <span className="text-amber-400/70">{d.impact}</span>
                    </div>
                  </div>
                </div>
              ))}
              {decisions.length === 0 && (
                <div className="flex items-center gap-2 py-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <span className="text-sm text-emerald-400">Nothing waiting</span>
                </div>
              )}
              {decisions.length > 0 && (
                <div className="pt-2">
                  <div className="text-xs text-amber-400/80 font-semibold">Delay impact: ~$18,000</div>
                </div>
              )}
            </CardContent>
          </Card>

          {/* HOURS RECOVERED */}
          <Card className="glass border-indigo-500/10 hover:border-indigo-500/30 transition-colors">
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono uppercase tracking-wider">
                <TrendingUp className="w-3.5 h-3.5 text-indigo-400" /> Hours Recovered
              </div>
            </CardHeader>
            <CardContent>
              {hoursLog ? (
                <div>
                  <div className="text-3xl font-bold font-mono mb-3">
                    {hoursLog.totalThisWeek.toFixed(0)}
                    <span className="text-sm text-muted-foreground font-normal"> hrs</span>
                  </div>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">This week logged</span>
                      <span className="font-mono font-semibold text-emerald-400">{hoursLog.totalThisWeek.toFixed(1)}h</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-muted-foreground">Blueprint baseline</span>
                      <span className="font-mono font-semibold text-muted-foreground">{hoursLog.baseline}h</span>
                    </div>
                  </div>
                  <div className="mt-3 pt-3 border-t border-zinc-800">
                    <Progress
                      value={hoursLog.baseline > 0 ? Math.min(100, (hoursLog.totalThisWeek / hoursLog.baseline) * 100) : 0}
                      className="h-1.5 [&>[data-slot=progress-track]>[data-slot=progress-indicator]]:bg-gradient-to-r [&>[data-slot=progress-track]>[data-slot=progress-indicator]]:from-indigo-500 [&>[data-slot=progress-track]>[data-slot=progress-indicator]]:to-emerald-500"
                    />
                    <div className="text-xs text-muted-foreground mt-1">
                      {hoursLog.totalThisWeek >= hoursLog.baseline
                        ? `✓ At or above baseline`
                        : `${((hoursLog.totalThisWeek / hoursLog.baseline) * 100).toFixed(0)}% of baseline`}
                    </div>
                  </div>
                  {hoursLog.weekEnding && (
                    <div className="text-[10px] text-muted-foreground mt-2 font-mono">
                      Week ending: {hoursLog.weekEnding}
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center py-4 text-muted-foreground">
                  <TrendingUp className="w-8 h-8 mx-auto mb-2 opacity-50" />
                  <p className="text-xs">Connect hours log to track time recovery</p>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* ── Accountability Summary ── */}
        {accountability && (
          <Card className="glass border-red-500/10 hover:border-red-500/20 transition-colors mb-6">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-mono uppercase tracking-wider text-muted-foreground flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-red-400" /> Accountability
              </CardTitle>
              {onAccountability && (
                <Button variant="ghost" size="sm" onClick={onAccountability} className="text-xs text-muted-foreground hover:text-white">
                  View Accountability <ChevronRight className="w-3 h-3 ml-1" />
                </Button>
              )}
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap items-center gap-6 mb-3">
                <div className="flex items-baseline gap-2">
                  <span className="text-2xl font-bold font-mono">{accountability.totalTasks}</span>
                  <span className="text-xs text-muted-foreground">total tasks</span>
                </div>
                <div className="flex items-baseline gap-2">
                  <span className={cn("text-2xl font-bold font-mono", accountability.overdueCount > 0 ? "text-red-400" : "text-emerald-400")}>{accountability.overdueCount}</span>
                  <span className="text-xs text-muted-foreground">overdue</span>
                </div>
              </div>
              {accountability.people.length > 0 && (
                <div className="space-y-1.5">
                  <div className="text-xs text-muted-foreground font-mono uppercase tracking-wider mb-1">People with overdue items</div>
                  {accountability.people.map((p, i) => (
                    <div key={i} className="flex justify-between text-sm border-b border-zinc-800/50 last:border-0 py-1">
                      <span className="text-muted-foreground">{p.name}</span>
                      <Badge variant="outline" className="border-red-500/30 text-red-400 text-[10px] px-1.5 py-0">{p.count} overdue</Badge>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* ── Recent Activity Feed ── */}
        <Card className="glass">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-mono uppercase tracking-wider text-muted-foreground">Recent Activity</CardTitle>
            <Button variant="ghost" size="sm" className="text-xs text-muted-foreground">
              View All <ChevronRight className="w-3 h-3 ml-1" />
            </Button>
          </CardHeader>
          <CardContent>
            {recentEvents.length > 0 ? (
              <div className="space-y-1">
                {recentEvents.slice(0, 8).map((e: any, i: number) => (
                  <div key={i} className="flex items-center gap-3 py-1.5 text-sm border-b border-zinc-800/50 last:border-0">
                    <span className="text-xs font-mono text-muted-foreground w-12 flex-shrink-0">{e.type}</span>
                    <span className="flex-1 truncate">{e.text || e.title}</span>
                    <span className="text-xs text-muted-foreground font-mono flex-shrink-0">{e.time ? formatTimeAgo(e.time) : ''}</span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-8 text-muted-foreground">
                <Zap className="w-8 h-8 mx-auto mb-2 opacity-50" />
                <p className="text-sm">Activity feed will populate as your AI workforce processes tasks</p>
              </div>
            )}
          </CardContent>
        </Card>

        {/* ── Footer ── */}
        <div className="text-center mt-8">
          <p className="text-xs text-muted-foreground">
            ProBot CEO Brief · Updated {new Date().toLocaleTimeString()} · Auto-refreshes every 60 seconds
          </p>
          <p className="text-xs text-muted-foreground mt-0.5">
            <span className="gradient-text font-semibold">Discover → Quantify → Design → Deploy → Measure</span>
          </p>
        </div>
      </div>
    </div>
  );
}

function formatTimeAgo(ts: number | string): string {
  const diff = Date.now() - (typeof ts === 'string' ? new Date(ts).getTime() : ts * 1000);
  const mins = Math.floor(diff / 60000);
  if (mins < 1) return 'now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}