import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { cn } from "@/lib/utils";
import { ArrowLeft, Zap, Loader2, Sparkles } from "lucide-react";

/* ═══════════════════════════════════════════════════════════════
   FEATURE CATALOG — 8 features with descriptions
   ═══════════════════════════════════════════════════════════════ */
const FEATURES = [
  {
    id: "estimating",
    name: "Estimating Tools",
    description: "AI-powered cost estimation and quantity takeoffs from plans. Reduces estimating time by up to 60%.",
  },
  {
    id: "bidding",
    name: "Bidding Tools",
    description: "Automated bid generation, subcontractor solicitation, and bid leveling across projects.",
  },
  {
    id: "project_mgmt",
    name: "Project Management Tools",
    description: "Smart scheduling, RFI tracking, submittal management, and daily field report automation.",
  },
  {
    id: "field_ops",
    name: "Field Operations Tools",
    description: "Crew dispatch, time tracking, daily logs, and field-to-office communication automation.",
  },
  {
    id: "accounting",
    name: "Accounting Tools",
    description: "Automated invoice processing, lien waiver tracking, job cost allocation, and AP/AR workflows.",
  },
  {
    id: "client_comms",
    name: "Client Communications Tools",
    description: "Automated status updates, meeting summaries, follow-ups, and client portal integration.",
  },
  {
    id: "marketing",
    name: "Marketing Tools",
    description: "Lead nurturing, review management, social media automation, and content generation.",
  },
  {
    id: "compliance",
    name: "Compliance Tools",
    description: "Safety documentation, compliance reporting, COI tracking, and regulatory filing automation.",
  },
];

/* ═══════════════════════════════════════════════════════════════
   BLUEPRINT RESULT TYPE
   ═══════════════════════════════════════════════════════════════ */
interface BlueprintCategory {
  key: string;
  label: string;
  hoursPerWeek: number;
  recoveryPct: number;
  dollarValue: number;
}

interface BlueprintResult {
  categories: BlueprintCategory[];
  total_savings: number;
  total_hours: number;
  saved_at: string;
}

/* ═══════════════════════════════════════════════════════════════
   AGENT AUTOMATION PAGE
   ═══════════════════════════════════════════════════════════════ */
export default function AgentAutomation({ onBack }: { onBack: () => void }) {
  const [blueprintData, setBlueprintData] = useState<BlueprintResult | null>(null);
  const [blueprintLoading, setBlueprintLoading] = useState(true);
  const [blueprintError, setBlueprintError] = useState(false);
  const [enabledFeatures, setEnabledFeatures] = useState<Record<string, boolean>>({});
  const [toggling, setToggling] = useState<string | null>(null);
  const [defaultTab, setDefaultTab] = useState<string>("blueprint");

  useEffect(() => {
    (async () => {
      try {
        const r = await fetch("/api/blueprint/results");
        if (!r.ok) throw new Error("fetch failed");
        const data = await r.json();
        if (data && data.categories) {
          setBlueprintData(data);
        }
      } catch {
        setBlueprintError(true);
      }
      setBlueprintLoading(false);
    })();
  }, []);

  const handleToggle = async (featureId: string, enabled: boolean) => {
    setToggling(featureId);
    try {
      const r = await fetch("/api/features/activate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ feature_id: featureId, enabled }),
      });
      if (r.ok) {
        setEnabledFeatures((prev) => ({ ...prev, [featureId]: enabled }));
      }
    } catch {
      // silently fail
    }
    setToggling(null);
  };

  const activeFeatures = FEATURES.filter((f) => enabledFeatures[f.id]);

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
              <Zap className="w-5 h-5 text-emerald-400" />
              <span className="gradient-text">Feature Activation</span>
            </h1>
            <p className="text-xs text-muted-foreground">Activate AI features across your workflow</p>
          </div>
        </div>
      </header>

      <div className="max-w-5xl mx-auto px-6 py-8">
        <Tabs defaultValue="blueprint">
          <TabsList className="mb-8">
            <TabsTrigger value="blueprint">Blueprint Results</TabsTrigger>
            <TabsTrigger value="catalog">Feature Catalog</TabsTrigger>
            <TabsTrigger value="activated">
              Activated
              {activeFeatures.length > 0 && (
                <Badge className="ml-1.5 bg-emerald-500/20 text-emerald-400 border-emerald-500/30 text-[10px] px-1.5">
                  {activeFeatures.length}
                </Badge>
              )}
            </TabsTrigger>
          </TabsList>

          {/* ═══ BLUEPRINT RESULTS TAB ═══ */}
          <TabsContent value="blueprint">
            {blueprintLoading ? (
              <div className="flex items-center justify-center py-20">
                <Loader2 className="w-6 h-6 text-emerald-400 animate-spin" />
              </div>
            ) : blueprintError || !blueprintData ? (
              <Card className="glass border-zinc-800 text-center py-16">
                <CardContent>
                  <div className="flex flex-col items-center gap-4">
                    <div className="w-16 h-16 rounded-full bg-zinc-800/50 flex items-center justify-center">
                      <Zap className="w-8 h-8 text-zinc-600" />
                    </div>
                    <h3 className="text-lg font-semibold">No Blueprint results found</h3>
                    <p className="text-sm text-muted-foreground max-w-md">
                      Complete the Digital Twin Blueprint assessment to see your automation opportunities ranked by impact.
                    </p>
                    <Button
                      className="bg-gradient-to-r from-emerald-500 to-emerald-600 text-emerald-950 font-semibold mt-2"
                      onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}
                    >
                      <Sparkles className="w-4 h-4 mr-2" />
                      Take the Blueprint
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-3">
                {blueprintData.categories.map((cat) => (
                  <Card key={cat.key} className="glass border-zinc-800 hover:border-emerald-500/30 transition-colors">
                    <CardContent className="p-5">
                      <div className="flex items-center gap-4 flex-wrap">
                        <div className="flex-1 min-w-[120px]">
                          <div className="text-sm font-semibold">{cat.label}</div>
                          <div className="text-xs text-muted-foreground font-mono mt-0.5">
                            {cat.hoursPerWeek.toFixed(1)} hrs/week
                          </div>
                        </div>
                        <div className="flex-1 min-w-[100px]">
                          <div className="flex items-center gap-2">
                            <Progress
                              value={cat.recoveryPct}
                              className="h-2 flex-1 [&>[data-slot=progress-track]>[data-slot=progress-indicator]]:bg-gradient-to-r [&>[data-slot=progress-track]>[data-slot=progress-indicator]]:from-emerald-500 [&>[data-slot=progress-track]>[data-slot=progress-indicator]]:to-indigo-500"
                            />
                            <span className="text-xs font-mono text-emerald-400 w-10 text-right">
                              {Math.round(cat.recoveryPct)}%
                            </span>
                          </div>
                          <div className="text-[10px] text-muted-foreground mt-0.5">Recovery rate</div>
                        </div>
                        <div className="text-right min-w-[80px]">
                          <div className="text-sm font-bold text-emerald-400 font-mono">
                            ${Math.round(cat.dollarValue).toLocaleString()}
                          </div>
                          <div className="text-[10px] text-muted-foreground">Annual value</div>
                        </div>
                        <Button
                          size="sm"
                          className={cn(
                            "font-medium",
                            enabledFeatures[cat.key]
                              ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/30 hover:bg-emerald-500/30"
                              : "bg-gradient-to-r from-emerald-500 to-emerald-600 text-emerald-950 hover:from-emerald-400 hover:to-emerald-500"
                          )}
                          variant={enabledFeatures[cat.key] ? "outline" : "default"}
                          disabled={toggling === cat.key}
                          onClick={() => handleToggle(cat.key, !enabledFeatures[cat.key])}
                        >
                          {toggling === cat.key ? (
                            <Loader2 className="w-3 h-3 mr-1 animate-spin" />
                          ) : null}
                          {enabledFeatures[cat.key] ? "Active" : "Activate"}
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
                {/* Summary card */}
                <Card className="glass border-emerald-500/20 bg-emerald-500/5 mt-6">
                  <CardContent className="p-5">
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 text-center">
                      <div>
                        <div className="text-2xl font-bold font-mono text-emerald-400">
                          ${blueprintData.total_savings.toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground mt-1">Total Annual Savings</div>
                      </div>
                      <div>
                        <div className="text-2xl font-bold font-mono">
                          {blueprintData.total_hours.toLocaleString()}
                        </div>
                        <div className="text-xs text-muted-foreground mt-1">Hours Recovered</div>
                      </div>
                      <div>
                        <div className="text-2xl font-bold font-mono text-indigo-400">
                          {blueprintData.categories.length}
                        </div>
                        <div className="text-xs text-muted-foreground mt-1">Categories</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}
          </TabsContent>

          {/* ═══ FEATURE CATALOG TAB ═══ */}
          <TabsContent value="catalog">
            <p className="text-sm text-muted-foreground mb-6">Enable ProBot features to match your needs</p>
            <div className="grid sm:grid-cols-2 gap-4">
              {FEATURES.map((feature) => (
                <Card
                  key={feature.id}
                  className={cn(
                    "glass transition-all",
                    enabledFeatures[feature.id]
                      ? "border-emerald-500/30 bg-emerald-500/5"
                      : "border-zinc-800 hover:border-zinc-700"
                  )}
                >
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="font-semibold">{feature.name}</span>
                          {enabledFeatures[feature.id] && (
                            <Badge className="bg-emerald-500/20 text-emerald-400 border-emerald-500/30 text-[10px]">
                              Active
                            </Badge>
                          )}
                        </div>
                        <p className="text-xs text-muted-foreground mt-1.5 leading-relaxed">
                          {feature.description}
                        </p>
                      </div>
                      <button
                        onClick={() => handleToggle(feature.id, !enabledFeatures[feature.id])}
                        disabled={toggling === feature.id}
                        className={cn(
                          "relative inline-flex h-5 w-9 shrink-0 cursor-pointer items-center rounded-full border-2 border-transparent transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:cursor-not-allowed disabled:opacity-50",
                          enabledFeatures[feature.id]
                            ? "bg-emerald-500"
                            : "bg-zinc-700"
                        )}
                      >
                        <span
                          className={cn(
                            "pointer-events-none block h-4 w-4 rounded-full bg-white shadow-lg ring-0 transition-transform",
                            enabledFeatures[feature.id] ? "translate-x-4" : "translate-x-0"
                          )}
                        />
                      </button>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </TabsContent>

          {/* ═══ ACTIVATED TAB ═══ */}
          <TabsContent value="activated">
            {activeFeatures.length === 0 ? (
              <Card className="glass border-zinc-800 text-center py-16">
                <CardContent>
                  <div className="flex flex-col items-center gap-4">
                    <div className="w-16 h-16 rounded-full bg-zinc-800/50 flex items-center justify-center">
                      <Zap className="w-8 h-8 text-zinc-600" />
                    </div>
                    <h3 className="text-lg font-semibold">No features activated</h3>
                    <p className="text-sm text-muted-foreground max-w-md">
                      Browse the Feature Catalog and enable the AI features you want to activate.
                    </p>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-3">
                {activeFeatures.map((feature) => (
                  <Card key={feature.id} className="glass border-emerald-500/30 bg-emerald-500/5">
                    <CardContent className="p-5">
                      <div className="flex items-center justify-between">
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-semibold">{feature.name}</span>
                            <Badge className="bg-emerald-500/20 text-emerald-400 border-emerald-500/30">
                              Active
                            </Badge>
                          </div>
                          <p className="text-xs text-muted-foreground mt-1">{feature.description}</p>
                        </div>
                        <Button
                          variant="outline"
                          size="sm"
                          className="border-zinc-700 text-muted-foreground hover:text-red-400 hover:border-red-500/30"
                          disabled={toggling === feature.id}
                          onClick={() => handleToggle(feature.id, false)}
                        >
                          {toggling === feature.id ? (
                            <Loader2 className="w-3 h-3 mr-1 animate-spin" />
                          ) : null}
                          Deactivate
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}