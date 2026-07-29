import { useState, useCallback, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import { ArrowRight, ArrowLeft, Check, Sparkles, Save, LayoutDashboard, Mail, FileText, Brain, Key, ShieldCheck, GitCompare, Zap, BookOpen } from "lucide-react";
import CEODashboard from "./pages/CEODashboard";
import ProposalEngine from "./pages/ProposalEngine";
import CompanyIntelligence from "./pages/CompanyIntelligence";
import IntegrationsSettings from "./pages/IntegrationsSettings";
import AccountabilityDashboard from "./pages/AccountabilityDashboard";
import BidComparison from "./pages/BidComparison";
import AgentAutomation from "./pages/AgentAutomation";
import PlanReader from "./pages/PlanReader";
import ProBotFlow from "./pages/ProBotFlow";

/* ═══════════════════════════════════════════════════════════════
   STAGES & QUESTIONS — 7 stages, 34 questions
   ═══════════════════════════════════════════════════════════════ */
const STAGES = [
  {
    id: "profile", title: "Company Profile", emoji: "🏢",
    questions: [
      { id: "company_name", label: "COMPANY NAME", text: "What is your company name?", type: "text", placeholder: "Acme Construction Co." },
      { id: "industry", label: "INDUSTRY", text: "What industry are you in?", type: "select", options: ["GC","Roofing","Electrical","HVAC","Plumbing","Other"] },
      { id: "employees", label: "EMPLOYEES", text: "How many employees?", type: "select", options: ["1-5","6-15","16-50","51-100","100+"] },
      { id: "revenue", label: "ANNUAL REVENUE", text: "What is your annual revenue?", type: "select", options: ["Under $500K","$500K-$2M","$2M-$5M","$5M-$15M","$15M+"] },
      { id: "services", label: "PRIMARY SERVICES", text: "What are your primary services?", type: "text", placeholder: "Commercial roofing, residential..." },
      { id: "growth_goal", label: "GROWTH GOAL", text: "Primary growth goal?", type: "select", options: ["Increase revenue","Improve margins","Scale operations","Work less, earn same","Enter new market"] },
      { id: "contact_name", label: "YOUR NAME", text: "What's your name?", type: "text", placeholder: "Graham Morris" },
      { id: "contact_email", label: "YOUR EMAIL", text: "What's your email? (We'll send your results here)", type: "text", placeholder: "graham@greentouchbuilders.com" },
    ]
  },
  {
    id: "company_dna", title: "Company DNA", emoji: "🧬",
    questions: [
      { id: "q1", label: "DECISIONS", text: "Who makes decisions?", type: "select", options: ["Owner solo","Leadership team","Department heads","Distributed"] },
      { id: "q2", label: "APPROVALS", text: "Where do approvals happen?", type: "select", options: ["Email","Meetings","Phone","Verbal/in-person","Software"] },
      { id: "q3", label: "SOFTWARE", text: "What software runs the company?", type: "textarea", placeholder: "QuickBooks, Procore, Excel..." },
      { id: "q4", label: "WORK START", text: "Where does work begin on a project?", type: "textarea", placeholder: "Signed contract arrives, PM creates job folder..." },
      { id: "q5", label: "WORK END", text: "Where does work end?", type: "textarea", placeholder: "Final walkthrough, punch list, invoice..." },
    ]
  },
  {
    id: "process_dna", title: "Process DNA", emoji: "⚙️",
    questions: [
      { id: "q1", label: "YESTERDAY", text: "Walk through yesterday. First thing?", type: "textarea", placeholder: "Opened laptop, checked emails..." },
      { id: "q2", label: "STUCK", text: "Where did someone get stuck?", type: "textarea", placeholder: "Waiting on architect RFI for 3 days..." },
      { id: "q3", label: "VOLUME", text: "How many emails/day? Calls?", type: "text", placeholder: "60 emails, 25 calls" },
      { id: "q4", label: "PAPERWORK", text: "Who creates the most paperwork?", type: "text", placeholder: "Office manager, ~3 hrs/day" },
      { id: "q5", label: "LONGEST PROCESS", text: "What process takes longest?", type: "textarea", placeholder: "Monthly billing..." },
      { id: "q6", label: "BIDS", text: "How many bids/week? Hours each?", type: "text", placeholder: "4 bids/week, ~6 hours each" },
      { id: "q7", label: "MEETINGS", text: "How many meetings/week? Avg length?", type: "text", placeholder: "8 meetings/week, 45 min avg" },
    ]
  },
  {
    id: "human_dna", title: "Human DNA", emoji: "👥",
    questions: [
      { id: "q1", label: "KEY EMPLOYEE", text: "Tell me about a key employee.", type: "textarea", placeholder: "Maria, lead PM. Can approve COs under $5K..." },
      { id: "q2", label: "REPETITIVE", text: "What do they do that feels repetitive?", type: "textarea", placeholder: "Same status update to 5 clients..." },
      { id: "q3", label: "BREAKS", text: "If they disappeared — what breaks?", type: "textarea", placeholder: "Scheduling collapses..." },
      { id: "q4", label: "TOOLS", text: "What software tools daily?", type: "text", placeholder: "Procore, Outlook, Excel..." },
      { id: "q5", label: "LOVE / HATE", text: "What do they love? Hate?", type: "textarea", placeholder: "Loves problem-solving. Hates data entry." },
    ]
  },
  {
    id: "knowledge_dna", title: "Knowledge DNA", emoji: "🧠",
    questions: [
      { id: "q1", label: "KNOWLEDGE HOME", text: "Where does critical knowledge live?", type: "textarea", placeholder: "Mostly in Bob's head. Some in Drive..." },
      { id: "q2", label: "TRIBAL", text: "What exists ONLY in someone's head?", type: "textarea", placeholder: "Which subs are reliable, pricing history..." },
      { id: "q3", label: "PLATFORMS", text: "What platforms hold data?", type: "textarea", placeholder: "QuickBooks, Procore, Google Drive..." },
      { id: "q4", label: "FIND CONTRACT", text: "Find a 2-year-old contract — how?", type: "text", placeholder: "Ask Susan, dig filing cabinet. 20-40 min." },
    ]
  },
  {
    id: "comm_dna", title: "Communication DNA", emoji: "📡",
    questions: [
      { id: "q1", label: "JOB ASSIGNMENT", text: "How are jobs assigned?", type: "text", placeholder: "PM calls foreman night before." },
      { id: "q2", label: "EMERGENCIES", text: "How are emergencies handled?", type: "textarea", placeholder: "Super calls PM, PM calls owner..." },
      { id: "q3", label: "BOTTLENECK", text: "Where do approvals stall?", type: "textarea", placeholder: "COs sit on owner's desk for days..." },
      { id: "q4", label: "MEETING DOCS", text: "How are meetings documented?", type: "text", placeholder: "Notes in notebook. Sometimes." },
      { id: "q5", label: "FORGOTTEN", text: "Who gets forgotten in comms?", type: "text", placeholder: "Field crews find out late." },
    ]
  },
  {
    id: "financial_dna", title: "Financial DNA", emoji: "💰",
    questions: [
      { id: "q1", label: "LEADS / CAC", text: "Where do leads come from?", type: "text", placeholder: "Mostly referrals. CAC ~$500." },
      { id: "q2", label: "MARGINS", text: "Best/worst profit margin?", type: "text", placeholder: "Design-build: 28%. Repairs: 10%." },
      { id: "q3", label: "INVOICING", text: "Walk through invoicing.", type: "textarea", placeholder: "30 invoices/month, manual QB. 45 days to paid." },
      { id: "q4", label: "MONEY LOST", text: "Where do you lose money?", type: "textarea", placeholder: "Untracked COs, rework, crews idle..." },
      { id: "q5", label: "PROFITABLE", text: "Most/least profitable service?", type: "text", placeholder: "Most: commercial flat roof. Least: emergency repairs." },
      { id: "q6", label: "RECURRING", text: "Recurring revenue? What %?", type: "text", placeholder: "Maintenance contracts: ~15%" },
      { id: "q7", label: "REPORTS", text: "What reports do you wish you had?", type: "textarea", placeholder: "Real-time job profitability, crew utilization..." },
    ]
  },
];

const TOTAL_QS = STAGES.reduce((s, st) => s + st.questions.length, 0);

/* ═══════════════════════════════════════════════════════════════
   ROI ENGINE
   ═══════════════════════════════════════════════════════════════ */
const WAGES: Record<string, number> = { Estimator: 90, PM: 85, Superintendent: 95, Admin: 45, Blended: 65 };
const REDUCTIONS: Record<string, number> = { proposals: 0.60, scheduling: 0.70, email: 0.60, meetings: 0.35, invoicing: 0.83, collections: 0.75, marketing: 0.50 };

function parseNum(s: string, fallback: number): number {
  if (!s) return fallback;
  const m = s.match(/[\d.]+/);
  return m ? parseFloat(m[0]) : fallback;
}

function computeROI(answers: Record<string, string>) {
  const bidsPerWeek = parseNum(answers["process_dna_q6"] || "", 4);
  const hrsPerBid = parseNum(answers["process_dna_q6"]?.match(/~?\s*(\d+)\s*(?:hrs?|hours?)/)?.[1] || "6", 6);
  const meetingsPerWeek = parseNum(answers["process_dna_q7"] || "", 8);
  const minsPerMeeting = parseNum(answers["process_dna_q7"] || "", 45);
  const emailsPerDay = parseNum(answers["process_dna_q3"] || "", 60);
  const invoicesPerMonth = parseNum(answers["financial_dna_q3"] || "", 30);

  const categories = [
    { key: "proposals", label: "Proposals & Bids", emoji: "📐", wage: WAGES.Estimator, reduction: REDUCTIONS.proposals,
      beforeHrs: hrsPerBid, count: bidsPerWeek * 50, unit: "hrs/bid", reductionLabel: "60%" },
    { key: "scheduling", label: "Scheduling & Dispatch", emoji: "📅", wage: WAGES.PM, reduction: REDUCTIONS.scheduling,
      beforeHrs: 1.5, count: bidsPerWeek * 50 * 2, unit: "hrs/event", reductionLabel: "70%" },
    { key: "email", label: "Email & Comms", emoji: "💬", wage: WAGES.Blended, reduction: REDUCTIONS.email,
      beforeHrs: 9/60, count: emailsPerDay * 250, unit: "min/email", reductionLabel: "60%" },
    { key: "meetings", label: "Meetings", emoji: "🎙️", wage: WAGES.Blended, reduction: REDUCTIONS.meetings,
      beforeHrs: minsPerMeeting/60, count: meetingsPerWeek * 50 * 6, unit: "hrs/meeting", reductionLabel: "35%" },
    { key: "invoicing", label: "Invoicing", emoji: "🧾", wage: WAGES.Admin, reduction: REDUCTIONS.invoicing,
      beforeHrs: 30/60, count: invoicesPerMonth * 12, unit: "min/invoice", reductionLabel: "83%" },
    { key: "collections", label: "Collections", emoji: "💰", wage: WAGES.Admin, reduction: REDUCTIONS.collections,
      beforeHrs: 15/60, count: invoicesPerMonth * 12, unit: "min/invoice", reductionLabel: "75%" },
    { key: "marketing", label: "Marketing", emoji: "📢", wage: WAGES.Blended, reduction: REDUCTIONS.marketing,
      beforeHrs: 2, count: 52, unit: "hrs/week", reductionLabel: "50%" },
  ];

  const results = categories.map(c => {
    const beforeTotal = c.beforeHrs * c.count;
    const afterTotal = beforeTotal * (1 - c.reduction);
    const savings = beforeTotal * c.reduction * c.wage;
    return { ...c, beforeTotal, afterTotal, savings, hoursRecovered: beforeTotal * c.reduction };
  });

  const totalSavings = results.reduce((s, r) => s + r.savings, 0);
  const totalBefore = results.reduce((s, r) => s + r.beforeTotal, 0);
  const totalRecovered = results.reduce((s, r) => s + r.hoursRecovered, 0);

  return { categories: results, total_savings: Math.round(totalSavings), total_before_hours: Math.round(totalBefore), total_recovered: Math.round(totalRecovered), bidsPerWeek, hrsPerBid, emailsPerDay, meetingsPerWeek, invoicesPerMonth };
}

function computeScores(answers: Record<string, string>) {
  const a = answers;
  const dims = [
    { name: "Operational Intelligence", key: "ops", score: Math.min(95, 40 + (a["process_dna_q5"]?.length || 0) * 0.5 + (a["process_dna_q3"]?.length || 0) * 0.3) },
    { name: "Communication Maturity", key: "comm", score: Math.min(95, 35 + (a["comm_dna_q4"]?.length || 0) * 0.4 + (a["comm_dna_q5"]?.includes("late") ? 15 : 5)) },
    { name: "Knowledge Capture", key: "knowledge", score: Math.min(95, 30 + (a["knowledge_dna_q1"]?.includes("head") ? 10 : 30) + (a["knowledge_dna_q3"]?.length || 0) * 0.2) },
    { name: "Automation Readiness", key: "auto", score: Math.min(95, 25 + (a["company_dna_q4"]?.length || 0) * 0.4 + (a["process_dna_q4"]?.length || 0) * 0.3) },
    { name: "Executive Visibility", key: "exec", score: Math.min(95, 35 + (a["financial_dna_q7"]?.length || 0) * 0.5 + (a["process_dna_q7"]?.includes("min") ? 10 : 5)) },
  ];
  const overall = Math.round(dims.reduce((s, d) => s + d.score, 0) / dims.length);
  return { dimensions: dims.map(d => ({ ...d, score: Math.round(d.score) })), overall };
}

/* ═══════════════════════════════════════════════════════════════
   AGENT CATALOG (fallback)
   ═══════════════════════════════════════════════════════════════ */
const AGENT_CATALOG = [
  { name: "Estimator Agent", emoji: "📐", price: 450, role: "proposals", desc: "AI-assisted takeoffs and proposal writing" },
  { name: "Scheduling Agent", emoji: "📅", price: 350, role: "scheduling", desc: "Automated crew dispatch and calendar sync" },
  { name: "Communications Agent", emoji: "💬", price: 300, role: "email", desc: "Email drafting, triage, and summarization" },
  { name: "Meeting Agent", emoji: "🎙️", price: 250, role: "meetings", desc: "Meeting notes, action items, follow-ups" },
  { name: "Invoicing Agent", emoji: "🧾", price: 400, role: "invoicing", desc: "Automated invoicing from timecards" },
  { name: "Collections Agent", emoji: "💰", price: 350, role: "collections", desc: "Automated payment follow-up" },
  { name: "Marketing Agent", emoji: "📢", price: 350, role: "marketing", desc: "Social, reviews, lead nurture" },
  { name: "Knowledge Agent", emoji: "🧠", price: 400, role: "knowledge", desc: "Centralizes tribal knowledge" },
  { name: "Executive Agent", emoji: "👔", price: 500, role: "visibility", desc: "Daily briefings, KPI dashboards" },
];

/* ═══════════════════════════════════════════════════════════════
   APP
   ═══════════════════════════════════════════════════════════════ */
export default function App() {
  const [page, setPage] = useState<"hero" | "wizard" | "results" | "dashboard" | "proposals" | "intelligence" | "settings" | "accountability" | "bids" | "automation" | "planning" | "flow">("hero");
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [savedId, setSavedId] = useState<string | null>(null);

  const handleComplete = useCallback((a: Record<string, string>) => {
    setAnswers(a);
    setPage("results");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }, []);

  return (
    <div className="min-h-screen bg-background">
      {page === "hero" && <HeroPage onStart={() => setPage("wizard")} onDashboard={() => setPage("dashboard")} onProposals={() => setPage("proposals")} onIntelligence={() => setPage("intelligence")} onSettings={() => setPage("settings")} onAccountability={() => setPage("accountability")} onBids={() => setPage("bids")} onAutomation={() => setPage("automation")} onPlanning={() => setPage("planning")} onFlow={() => setPage("flow")} />}
      {page === "dashboard" && <CEODashboard onBack={() => setPage("hero")} onAccountability={() => setPage("accountability")} onBidCompare={() => setPage("bids")} />}
      {page === "proposals" && <ProposalEngine onBack={() => setPage("hero")} onBidCompare={() => setPage("bids")} />}
      {page === "intelligence" && <CompanyIntelligence onBack={() => setPage("hero")} />}
      {page === "settings" && <IntegrationsSettings onBack={() => setPage("hero")} />}
      {page === "accountability" && <AccountabilityDashboard onBack={() => setPage("hero")} />}
      {page === "bids" && <BidComparison onBack={() => setPage("hero")} />}
      {page === "automation" && <AgentAutomation onBack={() => setPage("hero")} />}
      {page === "planning" && <PlanReader onBack={() => setPage("hero")} onProposals={() => setPage("proposals")} />}
      {page === "flow" && <ProBotFlow onStart={() => setPage("wizard")} onBack={() => setPage("hero")} />}
      {page === "wizard" && <BlueprintWizard onComplete={handleComplete} />}
      {page === "results" && <BlueprintResults answers={answers} savedId={savedId} setSavedId={setSavedId} onRestart={() => { setAnswers({}); setPage("hero"); }} />}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════
   HERO PAGE
   ═══════════════════════════════════════════════════════════════ */
function HeroPage({ onStart, onDashboard, onProposals, onIntelligence, onSettings, onAccountability, onBids, onAutomation, onPlanning, onFlow }: { onStart: () => void; onDashboard: () => void; onProposals: () => void; onIntelligence: () => void; onSettings: () => void; onAccountability: () => void; onBids: () => void; onAutomation: () => void; onPlanning: () => void; onFlow: () => void }) {
  return (
    <div className="relative min-h-screen flex flex-col items-center justify-center px-4">
      {/* Background glow — responsive sizing so mobile doesn't overflow */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute -top-20 sm:-top-40 left-1/2 -translate-x-1/2 w-[350px] h-[250px] sm:w-[600px] sm:h-[450px] bg-emerald-500/10 rounded-full blur-[80px] sm:blur-[120px]" />
        <div className="absolute top-40 right-1/4 w-[150px] h-[150px] sm:w-[300px] sm:h-[300px] bg-indigo-500/10 rounded-full blur-[60px] sm:blur-[100px] hidden sm:block" />
      </div>

      <div className="relative z-10 text-center max-w-2xl">
        <Badge variant="outline" className="mb-8 px-4 py-2 text-sm border-emerald-500/30 text-emerald-400 bg-emerald-500/5">
          <img src="/app/assets/gtb-logo.jpg" alt="Green Touch Builders" className="w-12 h-8 object-contain mr-2" />
          The ProBot Method™
        </Badge>

        <h1 className="text-5xl sm:text-7xl font-bold tracking-tight mb-6">
          Build Your Company's{" "}
          <span className="gradient-text">Digital Twin</span>
        </h1>

        <p className="text-lg sm:text-xl text-muted-foreground mb-10 max-w-lg mx-auto leading-relaxed">
          A 7-stage assessment that maps your operations, quantifies waste, and designs an AI workforce with measurable ROI.
        </p>

        <div className="flex flex-col sm:flex-row gap-3 sm:gap-4 justify-center mb-12 sm:mb-16">
          <Button size="lg" className="text-sm sm:text-lg px-4 sm:px-8 py-4 sm:py-6 bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950 font-semibold shadow-lg shadow-emerald-500/20" onClick={onStart}>
            Begin the Blueprint
            <ArrowRight className="ml-2 w-4 h-4 sm:w-5 sm:h-5" />
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-emerald-500/50 hover:text-emerald-400" variant="outline" onClick={onDashboard}>
            <LayoutDashboard className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            CEO Brief
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-indigo-500/50 hover:text-indigo-400" variant="outline" onClick={onProposals}>
            <FileText className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Proposal Engine
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-violet-500/50 hover:text-violet-400" variant="outline" onClick={onIntelligence}>
            <Brain className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Company Intelligence
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-emerald-500/30 hover:text-emerald-400" variant="outline" onClick={onSettings}>
            <Key className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Integrations
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-amber-500/50 hover:text-amber-400" variant="outline" onClick={onAccountability}>
            <ShieldCheck className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Accountability
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-emerald-500/50 hover:text-emerald-400" variant="outline" onClick={onBids}>
            <GitCompare className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Bid Compare
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-yellow-500/50 hover:text-yellow-400" variant="outline" onClick={onAutomation}>
            <Zap className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Automation
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-indigo-500/50 hover:text-indigo-400" variant="outline" onClick={onPlanning}>
            <FileText className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            Plan Reader
          </Button>
          <Button size="default" className="text-sm sm:text-lg px-4 sm:px-8 py-3 sm:py-6 border-zinc-700 hover:border-emerald-500/50 hover:text-emerald-400" variant="outline" onClick={onFlow}>
            <BookOpen className="mr-2 w-4 h-4 sm:w-5 sm:h-5" />
            How It Works
          </Button>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8 max-w-md mx-auto">
          {[
            { num: "7", label: "Stages" },
            { num: "34", label: "Questions" },
            { num: "~8 min", label: "To Complete" },
          ].map((s) => (
            <div key={s.label} className="text-center">
              <div className="text-2xl font-bold text-emerald-400 font-mono">{s.num}</div>
              <div className="text-xs text-muted-foreground mt-1">{s.label}</div>
            </div>
          ))}
        </div>

        {/* ── Telegram bots ── */}
        <div className="mt-12 text-center">
          <p className="text-sm text-muted-foreground mb-4">🤖 Chat with us on Telegram</p>
          <div className="flex flex-wrap items-center justify-center gap-3">
            <a
              href="https://t.me/ProbotAiBot"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 hover:bg-blue-500/20 hover:border-blue-500/50 transition-colors text-sm font-mono"
            >
              🤖 @ProbotAiBot
            </a>
            <a
              href="https://t.me/WorkerProbot"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 hover:bg-blue-500/20 hover:border-blue-500/50 transition-colors text-sm font-mono"
            >
              📱 @WorkerProbot
            </a>
          </div>
        </div>

        <p className="text-xs text-muted-foreground mt-16">
          ProBot · Digital Twin Blueprint · We Build Different
        </p>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════
   BLUEPRINT WIZARD
   ═══════════════════════════════════════════════════════════════ */
function BlueprintWizard({ onComplete }: { onComplete: (answers: Record<string, string>) => void }) {
  const [stageIdx, setStageIdx] = useState(0);
  const [qIdx, setQIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [anim, setAnim] = useState<"in" | "out">("in");

  const stage = STAGES[stageIdx];
  const q = stage.questions[qIdx];
  const key = `${stage.id}_${q.id}`;
  const totalDone = STAGES.slice(0, stageIdx).reduce((s, st) => s + st.questions.length, 0) + qIdx;
  const pct = Math.round((totalDone / TOTAL_QS) * 100);

  const goNext = () => {
    if (!answers[key]?.trim()) return;
    setAnim("out");
    setTimeout(() => {
      if (qIdx < stage.questions.length - 1) { setQIdx(qIdx + 1); }
      else if (stageIdx < STAGES.length - 1) { setStageIdx(stageIdx + 1); setQIdx(0); }
      else { onComplete({ ...answers }); return; }
      setAnim("in");
    }, 150);
  };

  const goBack = () => {
    setAnim("out");
    setTimeout(() => {
      if (qIdx > 0) setQIdx(qIdx - 1);
      else if (stageIdx > 0) { setStageIdx(stageIdx - 1); setQIdx(STAGES[stageIdx - 1].questions.length - 1); }
      setAnim("in");
    }, 150);
  };

  const handleKey = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && q.type !== "textarea") goNext();
  };

  const jumpToStage = (i: number) => {
    if (i <= stageIdx) { setStageIdx(i); setQIdx(0); }
  };

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      {/* Progress */}
      <div className="mb-8">
        <div className="flex justify-between text-xs text-muted-foreground mb-2 font-mono">
          <span>Stage {stageIdx} · {stage.title}</span>
          <span>{totalDone + 1} / {TOTAL_QS}</span>
        </div>
        <Progress value={pct} className="h-2" />
      </div>

      {/* Stage dots */}
      <div className="flex gap-2 justify-center mb-8 flex-wrap">
        {STAGES.map((s, i) => (
          <button
            key={s.id}
            onClick={() => jumpToStage(i)}
            className={cn(
              "h-1.5 rounded-full transition-all cursor-pointer",
              i === stageIdx ? "w-12 bg-emerald-500" : i < stageIdx ? "w-8 bg-emerald-600/50" : "w-8 bg-zinc-800"
            )}
          />
        ))}
      </div>

      {/* Question card */}
      <div className={cn("transition-all duration-150", anim === "out" ? "opacity-0 translate-y-2" : "opacity-100")}>
        <Card className="glass border-zinc-800">
          <CardHeader>
            <Badge variant="outline" className="w-fit mb-2 text-xs border-emerald-500/30 text-emerald-400">
              {stage.emoji} {stage.title}
            </Badge>
            <CardDescription className="text-xs font-mono text-muted-foreground uppercase tracking-wider">{q.label}</CardDescription>
            <CardTitle className="text-xl">{q.text}</CardTitle>
          </CardHeader>
          <CardContent>
            {q.type === "select" ? (
              <div className="grid gap-2">
                {(q.options || []).map((opt) => (
                  <button
                    key={opt}
                    onClick={() => { setAnswers(a => ({ ...a, [key]: opt })); }}
                    className={cn(
                      "w-full text-left px-4 py-3 rounded-lg border transition-all text-sm",
                      answers[key] === opt
                        ? "border-emerald-500 bg-emerald-500/10 text-emerald-300"
                        : "border-zinc-800 bg-zinc-900/50 hover:border-zinc-700 text-zinc-300"
                    )}
                  >
                    {opt}
                  </button>
                ))}
              </div>
            ) : q.type === "textarea" ? (
              <Textarea
                placeholder={q.placeholder}
                value={answers[key] || ""}
                onChange={(e) => setAnswers(a => ({ ...a, [key]: e.target.value }))}
                className="min-h-[120px] bg-zinc-900/50 border-zinc-800 focus:border-emerald-500/50"
              />
            ) : (
              <Input
                placeholder={q.placeholder}
                value={answers[key] || ""}
                onChange={(e) => setAnswers(a => ({ ...a, [key]: e.target.value }))}
                onKeyDown={handleKey}
                className="bg-zinc-900/50 border-zinc-800 focus-visible:ring-emerald-500/30 h-12 text-base"
                autoFocus
              />
            )}
          </CardContent>
        </Card>
      </div>

      {/* Navigation */}
      <div className="flex justify-between mt-6">
        <Button variant="ghost" onClick={goBack} disabled={stageIdx === 0 && qIdx === 0} className="text-muted-foreground">
          <ArrowLeft className="w-4 h-4 mr-2" /> Back
        </Button>
        <Button
          onClick={goNext}
          disabled={!answers[key]?.trim()}
          className={cn(
            "bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950 font-semibold",
            stageIdx === STAGES.length - 1 && qIdx === stage.questions.length - 1 && "from-indigo-500 to-violet-600 hover:from-indigo-400 hover:to-violet-500"
          )}
        >
          {stageIdx === STAGES.length - 1 && qIdx === stage.questions.length - 1 ? (
            <>See Results <Check className="ml-2 w-4 h-4" /></>
          ) : (
            <>Next <ArrowRight className="ml-2 w-4 h-4" /></>
          )}
        </Button>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════════
   RESULTS PAGE
   ═══════════════════════════════════════════════════════════════ */
function BlueprintResults({ answers, savedId, setSavedId, onRestart }: {
  answers: Record<string, string>;
  savedId: string | null;
  setSavedId: (id: string) => void;
  onRestart: () => void;
}) {
  const roi = computeROI(answers);
  const scores = computeScores(answers);
  const companyName = answers["profile_company_name"] || "Your Company";
  const [saving, setSaving] = useState(false);
  const [emailing, setEmailing] = useState(false);
  const [emailed, setEmailed] = useState(false);

  // Persist blueprint results to server when results page is shown
  useEffect(() => {
    (async () => {
      try {
        const payload = {
          categories: roi.categories.map(c => ({
            key: c.key,
            label: c.label,
            before_hrs: c.beforeHrs,
            count: c.count,
            reduction: c.reduction,
            before_total: c.beforeTotal,
            after_total: c.afterTotal,
            savings: c.savings,
            hours_recovered: c.hoursRecovered,
          })),
          total_savings: roi.total_savings,
          total_before_hours: roi.total_before_hours,
          total_recovered: roi.total_recovered,
          saved_at: new Date().toISOString(),
        };
        await fetch("/api/blueprint/save", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
      } catch {
        // silently fail — data persistence is best-effort
      }
    })();
  }, []);

  const agents = AGENT_CATALOG.filter(a => roi.categories.some(c => c.key === a.role && c.savings > 1000))
    .sort((a, b) => {
      const sa = roi.categories.find(c => c.key === a.role)?.savings || 0;
      const sb = roi.categories.find(c => c.key === b.role)?.savings || 0;
      return sb - sa;
    })
    .slice(0, 5);

  const totalMonthly = agents.reduce((s, a) => s + a.price, 0);
  const totalAnnual = agents.reduce((s, a) => s + (roi.categories.find(c => c.key === a.role)?.savings || 0), 0);
  const roiX = totalMonthly > 0 ? (totalAnnual / (totalMonthly * 12)).toFixed(1) : "∞";

  const handleSave = async () => {
    setSaving(true);
    try {
      const r = await fetch("/api/blueprint", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ company_data: answers, roi_data: roi, scores, company_name: companyName, industry: answers["profile_industry"] || "GC", total_savings: roi.total_savings, overall_score: scores.overall, stage: "completed" }),
      });
      const d = await r.json();
      if (d.ok) setSavedId(d.id);
    } catch (e) { /* ignore */ }
    setSaving(false);
  };

  const handleEmail = async () => {
    setEmailing(true);
    try {
      const topCategories = roi.categories
        .sort((a, b) => b.savings - a.savings)
        .slice(0, 5)
        .map(c => ({ label: c.label, savings: Math.round(c.savings) }));
      const r = await fetch("/api/blueprint/email", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          company_name: companyName,
          total_savings: roi.total_savings,
          contact_email: answers["profile_contact_email"] || "contact@probot.work",
          top_categories: topCategories,
          agents: agents.map(a => ({ name: a.name, price: a.price, desc: a.desc })),
        }),
      });
      const d = await r.json();
      if (d.ok) setEmailed(true);
    } catch (e) { /* ignore */ }
    setEmailing(false);
  };

  const SectionTitle = ({ emoji, children }: { emoji: string; children: React.ReactNode }) => (
    <div className="flex items-center gap-3 mb-6">
      <span className="text-2xl">{emoji}</span>
      <h2 className="text-xl font-bold">{children}</h2>
    </div>
  );

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      {/* Hero */}
      <div className="text-center mb-16 relative">
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-64 h-64 bg-emerald-500/10 rounded-full blur-[80px]" />
        </div>
        <Badge variant="outline" className="mb-4 border-emerald-500/30 text-emerald-400 bg-emerald-500/5 relative">
          <Sparkles className="w-4 h-4 mr-2" /> Digital Twin Created
        </Badge>
        <h1 className="text-4xl sm:text-5xl font-bold mb-4 relative">
          <span className="gradient-text">{companyName}</span>
        </h1>
        <div className="text-6xl font-bold font-mono text-emerald-400 relative mt-4">
          ${roi.total_savings.toLocaleString()}
        </div>
        <p className="text-sm text-muted-foreground mt-2">Annual Recoverable Value</p>
      </div>

      {/* ROI Breakdown */}
      <SectionTitle emoji="📊">ROI Engine</SectionTitle>
      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-12">
        {roi.categories.map((c) => (
          <Card key={c.key} className="glass hover:border-emerald-500/30 transition-colors">
            <CardContent className="p-5">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-xl">{c.emoji}</span>
                <span className="text-sm font-medium">{c.label}</span>
              </div>
              <div className="text-xs text-muted-foreground mb-2">−{c.reductionLabel} time</div>
              <div className="flex items-baseline gap-2 mb-1">
                <span className="text-lg font-bold text-emerald-400">${Math.round(c.savings).toLocaleString()}</span>
                <span className="text-xs text-muted-foreground">/year</span>
              </div>
              <div className="text-xs text-muted-foreground">{Math.round(c.hoursRecovered)} hrs recovered</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Totals */}
      <Card className="glass glow-emerald mb-12">
        <CardContent className="p-6 text-center">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
            <div>
              <div className="text-3xl font-bold font-mono text-emerald-400">${roi.total_savings.toLocaleString()}</div>
              <div className="text-xs text-muted-foreground mt-1">Annual Savings</div>
            </div>
            <div>
              <div className="text-3xl font-bold font-mono">{roi.total_recovered.toLocaleString()}</div>
              <div className="text-xs text-muted-foreground mt-1">Hours Recovered</div>
            </div>
            <div>
              <div className="text-3xl font-bold font-mono">{(roi.total_recovered / roi.total_before_hours * 100).toFixed(0)}%</div>
              <div className="text-xs text-muted-foreground mt-1">Reduction</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Digital Twin Score */}
      <SectionTitle emoji="🎯">Digital Twin Score</SectionTitle>
      <Card className="glass mb-12">
        <CardContent className="p-6">
          <div className="flex items-center justify-center mb-8">
            <div className="text-center">
              <div className="text-5xl font-bold font-mono gradient-text">{scores.overall}</div>
              <div className="text-xs text-muted-foreground mt-1">Overall Score /100</div>
            </div>
          </div>
          <div className="space-y-4">
            {scores.dimensions.map((d) => (
              <div key={d.key}>
                <div className="flex justify-between text-sm mb-1">
                  <span>{d.name}</span>
                  <span className="font-mono text-emerald-400">{d.score}</span>
                </div>
                <Progress value={d.score} className="h-2 [&>div]:bg-gradient-to-r [&>div]:from-emerald-500 [&>div]:to-indigo-500" />
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* AI Workforce */}
      <SectionTitle emoji="🤖">Recommended AI Workforce</SectionTitle>
      <div className="space-y-3 mb-12">
        {agents.map((a, i) => {
          const cat = roi.categories.find(c => c.key === a.role);
          return (
            <Card key={a.role} className={cn("glass hover:border-emerald-500/30 transition-all", i === 0 && "border-emerald-500/30")}>
              <CardContent className="p-4 flex items-center gap-4">
                <div className="text-3xl">{a.emoji}</div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-semibold">{a.name}</span>
                    {i === 0 && <Badge className="bg-emerald-500/10 text-emerald-400 border-emerald-500/30 text-[10px]">TOP PICK</Badge>}
                  </div>
                  <p className="text-xs text-muted-foreground mt-0.5">{a.desc}</p>
                </div>
                <div className="text-right">
                  <div className="font-mono font-bold">${a.price}<span className="text-xs text-muted-foreground">/mo</span></div>
                  {cat && <div className="text-xs text-emerald-400">Save ${Math.round(cat.savings).toLocaleString()}/yr</div>}
                </div>
              </CardContent>
            </Card>
          );
        })}
        {agents.length > 0 && (
          <Card className="glass border-emerald-500/20 bg-emerald-500/5">
            <CardContent className="p-4">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 text-center">
                <div><div className="font-mono font-bold text-lg">${totalMonthly}/mo</div><div className="text-[10px] text-muted-foreground">Monthly</div></div>
                <div><div className="font-mono font-bold text-lg text-emerald-400">${totalAnnual.toLocaleString()}</div><div className="text-[10px] text-muted-foreground">Annual Savings</div></div>
                <div><div className="font-mono font-bold text-lg text-indigo-400">{roiX}x</div><div className="text-[10px] text-muted-foreground">ROI</div></div>
              </div>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Save + CTA */}
      <div className="text-center space-y-4">
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Button onClick={handleSave} disabled={saving || !!savedId} className="bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950" size="lg">
            <Save className="w-4 h-4 mr-2" />
            {savedId ? `✓ Saved · ${savedId}` : saving ? "Saving..." : "Save Blueprint"}
          </Button>
          <Button onClick={handleEmail} disabled={emailing || emailed} variant="outline" className="border-indigo-500/50 hover:border-indigo-400 hover:text-indigo-400" size="lg">
            <Mail className="w-4 h-4 mr-2" />
            {emailed ? "✓ Emailed" : emailing ? "Sending..." : "Email Results"}
          </Button>
        </div>
        {savedId && (
          <p className="text-xs text-muted-foreground font-mono">
            Shareable: {window.location.origin}/blueprint.html?id={savedId}
          </p>
        )}
        <div className="pt-4">
          <Button variant="outline" onClick={onRestart} size="sm" className="text-muted-foreground">Start New Assessment</Button>
        </div>
      </div>

      <p className="text-center text-xs text-muted-foreground mt-16">
        ProBot Method™ · Discover → Quantify → Design → Deploy → Measure
      </p>
    </div>
  );
}