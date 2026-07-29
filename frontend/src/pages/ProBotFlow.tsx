import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";
import {
  Sparkles,
  FileText,
  Send,
  Check,
  HardHat,
  Award,
  ClipboardCheck,
  ArrowRight,
  Bot,
  MessageSquare,
  ArrowLeft,
} from "lucide-react";

/* ── Step data ── */
const STEPS = [
  {
    num: 1,
    title: "New Lead",
    icon: Sparkles,
    bot: "@ProbotAiBot",
    command: '/qualify "project name"',
    desc: "Score and qualify incoming leads with AI-powered analysis.",
    color: "text-amber-400",
    borderColor: "border-amber-500/30",
    bgColor: "bg-amber-500/10",
  },
  {
    num: 2,
    title: "Create Bid",
    icon: FileText,
    bot: "Proposal Engine",
    command: "Fill in project details",
    desc: "Enter scope, timeline, and budget on the Proposal Engine page.",
    color: "text-blue-400",
    borderColor: "border-blue-500/30",
    bgColor: "bg-blue-500/10",
  },
  {
    num: 3,
    title: "Build Proposal",
    icon: FileText,
    bot: "Proposal Engine",
    command: "Select templates, assign team",
    desc: "Choose templates, assign your team, and generate a 32-page document.",
    color: "text-indigo-400",
    borderColor: "border-indigo-500/30",
    bgColor: "bg-indigo-500/10",
  },
  {
    num: 4,
    title: "Send to Client",
    icon: Send,
    bot: "Proposal Engine",
    command: "Email from Generate tab",
    desc: "Email the finished proposal directly to the client from the Generate tab.",
    color: "text-violet-400",
    borderColor: "border-violet-500/30",
    bgColor: "bg-violet-500/10",
  },
  {
    num: 5,
    title: "Award",
    icon: Award,
    bot: "CEO Dashboard",
    command: "Mark as Awarded in Pipeline",
    desc: "Client signs the contract — move the project to Awarded in your Pipeline.",
    color: "text-emerald-400",
    borderColor: "border-emerald-500/30",
    bgColor: "bg-emerald-500/10",
  },
  {
    num: 6,
    title: "Build",
    icon: HardHat,
    bot: "@WorkerProbot",
    command: "/a /punch /rfi /clockin",
    desc: "Field crews run bot commands for daily logs, punch lists, RFIs, and time tracking.",
    color: "text-orange-400",
    borderColor: "border-orange-500/30",
    bgColor: "bg-orange-500/10",
  },
  {
    num: 7,
    title: "Close Out",
    icon: ClipboardCheck,
    bot: "Past Projects",
    command: "Final walkthrough, warranty",
    desc: "Complete final walkthrough, issue warranty docs, and archive to Past Projects.",
    color: "text-rose-400",
    borderColor: "border-rose-500/30",
    bgColor: "bg-rose-500/10",
  },
];

const OFFICE_COMMANDS = [
  { cmd: '/qualify "project name"', desc: "Score and rank new leads" },
  { cmd: "/draft proposal", desc: "Auto-generate initial proposal draft" },
  { cmd: "/research \"company name\"", desc: "Pull company intelligence report" },
  { cmd: "/pipeline status", desc: "Show all active project stages" },
  { cmd: "/brief", desc: "Daily CEO morning briefing" },
];

const FIELD_COMMANDS = [
  { cmd: "/a \"report text\"", desc: "Dictate or type a daily log entry" },
  { cmd: "/punch \"item\"", desc: "Log punch list item with photo" },
  { cmd: "/rfi \"question\"", desc: "Submit RFI to the office" },
  { cmd: "/clockin", desc: "Clock in with GPS timestamp" },
  { cmd: "/safety \"observation\"", desc: "Log a safety observation" },
];

/* ═══════════════════════════════════════════════════════════════
   PRO BOT FLOW PAGE
   ═══════════════════════════════════════════════════════════════ */
export default function ProBotFlow({
  onStart,
  onBack,
}: {
  onStart: () => void;
  onBack: () => void;
}) {
  return (
    <div className="min-h-screen bg-zinc-950 pb-20">
      {/* ── Header ── */}
      <header className="border-b border-zinc-800/50 glass sticky top-0 z-50 bg-zinc-950/80 backdrop-blur-xl">
        <div className="max-w-3xl mx-auto px-6 py-4 flex items-center gap-4">
          <Button
            variant="ghost"
            size="icon"
            onClick={onBack}
            className="text-muted-foreground hover:text-white"
          >
            <ArrowLeft className="w-5 h-5" />
          </Button>
          <div>
            <h1 className="text-xl font-bold flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-emerald-400" />
              <span className="gradient-text">The ProBot Method</span>
            </h1>
            <p className="text-xs text-muted-foreground">
              7 steps from lead to close — powered by ProBot AI
            </p>
          </div>
        </div>
      </header>

      <div className="max-w-3xl mx-auto px-6 py-8">
        {/* ── Intro card ── */}
        <Card className="glass border-zinc-800 mb-10">
          <CardContent className="p-6">
            <div className="flex items-start gap-4">
              <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center flex-shrink-0">
                <Bot className="w-6 h-6 text-emerald-400" />
              </div>
              <div>
                <h2 className="text-lg font-semibold mb-1">
                  Your AI-Powered Contracting Workflow
                </h2>
                <p className="text-sm text-muted-foreground leading-relaxed">
                  Each step below shows which ProBot handles the task and the
                  exact command to use. Follow this flow from lead qualification
                  through project close-out for a seamless, automated
                  contracting process.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* ── Step cards ── */}
        <div className="space-y-0">
          {STEPS.map((step, i) => {
            const Icon = step.icon;
            return (
              <div key={step.num}>
                {/* Step card */}
                <Card
                  className={cn(
                    "glass border-zinc-800 hover:border-zinc-700 transition-all group",
                    i === 0 && "border-l-4 border-l-emerald-500"
                  )}
                >
                  <CardContent className="p-5">
                    <div className="flex items-start gap-4">
                      {/* Step number badge */}
                      <div
                        className={cn(
                          "w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 border text-sm font-bold font-mono",
                          step.borderColor,
                          step.bgColor,
                          step.color
                        )}
                      >
                        {step.num}
                      </div>

                      {/* Content */}
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                          <Icon className={cn("w-4 h-4", step.color)} />
                          <h3 className="font-semibold">{step.title}</h3>
                        </div>
                        <p className="text-sm text-muted-foreground mb-3">
                          {step.desc}
                        </p>

                        {/* Bot command card */}
                        <div className="flex items-center gap-3 bg-zinc-900/60 border border-zinc-800 rounded-lg px-4 py-2.5">
                          <div className="flex items-center gap-1.5 flex-shrink-0">
                            {step.bot.startsWith("@") ? (
                              <MessageSquare className="w-3.5 h-3.5 text-emerald-400" />
                            ) : (
                              <Bot className="w-3.5 h-3.5 text-emerald-400" />
                            )}
                            <span className="text-xs font-mono text-emerald-400 font-semibold">
                              {step.bot}
                            </span>
                          </div>
                          <span className="text-zinc-700">|</span>
                          <code className="text-xs font-mono text-zinc-300 truncate">
                            {step.command}
                          </code>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                {/* Arrow between cards */}
                {i < STEPS.length - 1 && (
                  <div className="flex justify-center py-2">
                    <div className="w-8 h-8 rounded-full bg-zinc-900 border border-zinc-800 flex items-center justify-center">
                      <ArrowRight className="w-4 h-4 text-zinc-600" />
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* ── Which Bot Does What ── */}
        <div className="mt-12 mb-10">
          <div className="flex items-center gap-2 mb-6">
            <Bot className="w-5 h-5 text-emerald-400" />
            <h2 className="text-lg font-bold">Which Bot Does What?</h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Office Bot */}
            <Card className="glass border-zinc-800">
              <CardHeader className="pb-3">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center">
                    <Bot className="w-4 h-4 text-emerald-400" />
                  </div>
                  <div>
                    <CardTitle className="text-sm font-mono text-emerald-400">
                      @ProbotAiBot
                    </CardTitle>
                    <CardDescription className="text-xs">Office</CardDescription>
                     <a
                       href="https://t.me/ProbotAiBot"
                       target="_blank"
                       rel="noopener noreferrer"
                       className="inline-flex items-center gap-1 mt-1 text-xs text-blue-400 hover:text-blue-300 transition-colors"
                     >
                       🤖 Open @ProbotAiBot →
                     </a>
                    </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-2">
                {OFFICE_COMMANDS.map((c) => (
                  <div
                    key={c.cmd}
                    className="flex items-start gap-3 p-2.5 rounded-lg bg-zinc-900/40 border border-zinc-800/50 hover:border-emerald-500/20 transition-colors"
                  >
                    <code className="text-xs font-mono text-emerald-400 flex-shrink-0 pt-0.5">
                      {c.cmd}
                    </code>
                    <span className="text-xs text-muted-foreground">
                      {c.desc}
                    </span>
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* Field Bot */}
            <Card className="glass border-zinc-800">
              <CardHeader className="pb-3">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg bg-orange-500/10 border border-orange-500/30 flex items-center justify-center">
                    <HardHat className="w-4 h-4 text-orange-400" />
                  </div>
                  <div>
                    <CardTitle className="text-sm font-mono text-orange-400">
                      @WorkerProbot
                    </CardTitle>
                    <CardDescription className="text-xs">Field</CardDescription>
                    <a
                      href="https://t.me/WorkerProbot"
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 mt-1 text-xs text-blue-400 hover:text-blue-300 transition-colors"
                    >
                      📱 Open @WorkerProbot →
                    </a>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-2">
                {FIELD_COMMANDS.map((c) => (
                  <div
                    key={c.cmd}
                    className="flex items-start gap-3 p-2.5 rounded-lg bg-zinc-900/40 border border-zinc-800/50 hover:border-orange-500/20 transition-colors"
                  >
                    <code className="text-xs font-mono text-orange-400 flex-shrink-0 pt-0.5">
                      {c.cmd}
                    </code>
                    <span className="text-xs text-muted-foreground">
                      {c.desc}
                    </span>
                  </div>
                ))}
              </CardContent>
            </Card>
          </div>
        </div>

        {/* ── CTA ── */}
        <div className="text-center pt-4 pb-8">
          <Card className="glass border-emerald-500/20 bg-emerald-500/5 mb-6">
            <CardContent className="p-6">
              <Check className="w-8 h-8 text-emerald-400 mx-auto mb-3" />
              <h3 className="text-lg font-semibold mb-2">Ready to automate your workflow?</h3>
              <p className="text-sm text-muted-foreground mb-5 max-w-md mx-auto">
                Start your first project with the Blueprint Wizard and let ProBot
                AI handle the heavy lifting — from lead to close.
              </p>
              <Button
                size="lg"
                className="bg-gradient-to-r from-emerald-500 to-emerald-600 hover:from-emerald-400 hover:to-emerald-500 text-emerald-950 font-semibold shadow-lg shadow-emerald-500/20"
                onClick={onStart}
              >
                <Sparkles className="w-4 h-4 mr-2" />
                Start Your First Project
                <ArrowRight className="ml-2 w-4 h-4" />
              </Button>
            </CardContent>
          </Card>

          <p className="text-xs text-muted-foreground">
            ProBot Method™ · Lead → Bid → Propose → Send → Award → Build → Close
          </p>
        </div>
      </div>
    </div>
  );
}