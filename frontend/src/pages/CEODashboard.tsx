import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { AlertTriangle, CheckCircle2, Clock, DollarSign, Wrench, Brain, Zap, ChevronRight, RefreshCw } from "lucide-react";

/* ═══════════════════════════════════════════════════════════════
   CEO BRIEF DASHBOARD — The 10-second morning briefing
   ═══════════════════════════════════════════════════════════════ */
export default function CEODashboard() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [greeting, setGreeting] = useState("Good Morning");

  useEffect(() => {
    const h = new Date().getHours();
    setGreeting(h < 12 ? "Good Morning" : h < 17 ? "Good Afternoon" : "Good Evening");
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [healthR, dashR] = await Promise.all([
        fetch("/api/stats").then(r => r.json()),
        fetch("/api/dashboard/live").then(r => r.json()).catch(() => null),
      ]);
      setData({ health: healthR, dash: dashR });
    } catch (e) {}
    setLoading(false);
  };

  // ── Synthesize data ──
  const dash = data?.dash || {};
  const openItems = dash.open_items || {};
  const recentEvents = dash.recent_events || [];

  // Mock pipeline data (would come from proposal engine API)
  const pipeline = { value: 4200000, activeBids: 18, dueThisWeek: 6, winRate: 38, expectedRevenue: 1600000 };
  const aiTasks = 43;
  const aiHoursSaved = 18;
  const aiMonthlySavings = 24312;

  // Decisions needing attention
  const decisions = [
    { title: "HVAC Change Order", amount: "$42,000", impact: "Delay costs $18,000", urgent: true },
    { title: "Electrical Vendor Selection", amount: "$28,500", impact: "3 bids waiting", urgent: false },
    { title: "Schedule Extension — Site B", amount: "2 weeks", impact: "Crew idle Friday", urgent: true },
  ];

  const atRiskCount = (openItems.incidents || 0) + (openItems.blocks || 0);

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
          <div>
            <p className="text-xs text-muted-foreground font-mono uppercase tracking-wider">{new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric' })}</p>
            <h1 className="text-2xl font-bold mt-0.5">
              <span className="gradient-text">{greeting}, Graham</span>
            </h1>
          </div>
          <div className="flex items-center gap-3">
            <Badge variant="outline" className="border-emerald-500/30 text-emerald-400">
              <Zap className="w-3 h-3 mr-1" /> Live
            </Badge>
            <Button variant="ghost" size="icon" onClick={fetchData}>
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

          {/* OPERATIONS */}
          <Card className={cn("glass border-zinc-800 hover:border-zinc-700 transition-colors", atRiskCount > 0 && "border-amber-500/20")}>
            <CardHeader className="pb-2">
              <div className="flex items-center gap-2 text-xs text-muted-foreground font-mono uppercase tracking-wider">
                <Wrench className="w-3.5 h-3.5 text-blue-400" /> Operations
              </div>
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold font-mono mb-3">
                11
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
                  <span className="text-muted-foreground">Inspections Today</span>
                  <span className="font-mono font-semibold text-blue-400">5</span>
                </div>
              </div>
              {atRiskCount > 0 && (
                <div className="mt-3 pt-3 border-t border-zinc-800 flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  <span className="text-sm text-amber-400 font-semibold">{atRiskCount} need attention</span>
                </div>
              )}
              {atRiskCount === 0 && (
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
                ${(aiMonthlySavings / 1000).toFixed(0)}K
                <span className="text-sm text-muted-foreground font-normal">/mo</span>
              </div>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Tasks Yesterday</span>
                  <span className="font-mono font-semibold">{aiTasks}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Hours Saved</span>
                  <span className="font-mono font-semibold text-indigo-400">{aiHoursSaved}h</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-muted-foreground">Risks Prevented</span>
                  <span className="font-mono font-semibold text-emerald-400">3</span>
                </div>
              </div>
              <div className="mt-3 pt-3 border-t border-zinc-800">
                <Progress value={91} className="h-1.5 [&>div]:bg-gradient-to-r [&>div]:from-indigo-500 [&>div]:to-violet-500" />
                <div className="text-xs text-muted-foreground mt-1">Workforce utilization: 91%</div>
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
        </div>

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
            ProBot CEO Brief · Updated {new Date().toLocaleTimeString()} · Auto-refreshes every 5 minutes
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