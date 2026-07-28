import { useState, useMemo, useCallback, useEffect, useRef } from "react";
import { ArrowLeft, ArrowRight, Check, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

// ──────────────────────────────────────────────────────────────────────────────
// STAGE & QUESTION DEFINITIONS (from blueprint.html)
// ──────────────────────────────────────────────────────────────────────────────

interface QuestionOption {
  value: string;
  label: string;
}

interface Question {
  id: string;
  label: string;
  text: string;
  type: "text" | "textarea" | "select" | "single";
  placeholder?: string;
  options?: QuestionOption[];
}

interface Stage {
  id: string;
  title: string;
  subtitle: string;
  questions: Question[];
}

interface FlatQuestion {
  stageIndex: number;
  stageId: string;
  stageTitle: string;
  questionIndex: number;
  questionId: string;
  label: string;
  text: string;
  type: "text" | "textarea" | "select" | "single";
  placeholder?: string;
  options?: QuestionOption[];
  globalIndex: number;
}

const STAGES: Stage[] = [
  {
    id: "profile",
    title: "Company Profile",
    subtitle: "Quick context about your business",
    questions: [
      {
        id: "company_name", label: "COMPANY NAME",
        text: "What is your company name?", type: "text",
        placeholder: "Acme Construction Co.",
      },
      {
        id: "industry", label: "INDUSTRY",
        text: "What industry are you in?", type: "select",
        options: [
          { value: "GC", label: "General Contractor" },
          { value: "Roofing", label: "Roofing" },
          { value: "Electrical", label: "Electrical" },
          { value: "HVAC", label: "HVAC" },
          { value: "Plumbing", label: "Plumbing" },
          { value: "Other", label: "Other" },
        ],
      },
      {
        id: "employees", label: "EMPLOYEES",
        text: "How many employees?", type: "select",
        options: [
          { value: "1-5", label: "1-5" },
          { value: "6-15", label: "6-15" },
          { value: "16-50", label: "16-50" },
          { value: "51-100", label: "51-100" },
          { value: "100+", label: "100+" },
        ],
      },
      {
        id: "revenue", label: "ANNUAL REVENUE",
        text: "What is your annual revenue?", type: "select",
        options: [
          { value: "under_500k", label: "Under $500K" },
          { value: "500k_2m", label: "$500K - $2M" },
          { value: "2m_5m", label: "$2M - $5M" },
          { value: "5m_15m", label: "$5M - $15M" },
          { value: "15m_plus", label: "$15M+" },
        ],
      },
      {
        id: "services", label: "PRIMARY SERVICES",
        text: "What are your primary services?", type: "text",
        placeholder: "Commercial roofing, residential roof replacement, repairs...",
      },
      {
        id: "growth_goal", label: "GROWTH GOAL",
        text: "What is your primary growth goal?", type: "select",
        options: [
          { value: "more_revenue", label: "Increase revenue" },
          { value: "higher_margin", label: "Improve profit margins" },
          { value: "scale", label: "Scale operations" },
          { value: "efficiency", label: "Work less, earn the same" },
          { value: "new_market", label: "Enter new market" },
        ],
      },
    ],
  },
  {
    id: "company_dna",
    title: "Company DNA",
    subtitle: "How decisions, approvals, and work flow",
    questions: [
      {
        id: "q1", label: "DECISIONS",
        text: "Who makes decisions in your company?", type: "single",
        options: [
          { value: "owner_solo", label: "Owner solo" },
          { value: "leadership_team", label: "Leadership team" },
          { value: "department_heads", label: "Department heads" },
          { value: "distributed", label: "Distributed across team" },
        ],
      },
      {
        id: "q2", label: "APPROVALS",
        text: "Where do approvals happen?", type: "single",
        options: [
          { value: "email", label: "Email" },
          { value: "meetings", label: "Meetings" },
          { value: "phone", label: "Phone" },
          { value: "verbal", label: "Verbal / in-person" },
          { value: "software", label: "Software / system" },
        ],
      },
      {
        id: "q3", label: "SOFTWARE",
        text: "What software runs the company?", type: "textarea",
        placeholder: "QuickBooks, Procore, Excel spreadsheets, Google Workspace, WhatsApp...",
      },
      {
        id: "q4", label: "WORK START",
        text: "Where does work begin? Describe the start of a typical project.", type: "textarea",
        placeholder: "A signed contract arrives, then the PM creates a job folder, calls the subs...",
      },
      {
        id: "q5", label: "WORK END",
        text: "Where does work end? Describe project closeout.", type: "textarea",
        placeholder: "Final walkthrough, punch list, invoice sent, warranty docs filed...",
      },
    ],
  },
  {
    id: "process_dna",
    title: "Process DNA",
    subtitle: "Your daily operational reality",
    questions: [
      {
        id: "q1", label: "YESTERDAY",
        text: "Walk through yesterday. What happened first?", type: "textarea",
        placeholder: "Opened laptop, checked 40 emails, called the supplier about the delayed material...",
      },
      {
        id: "q2", label: "STUCK",
        text: "Where did someone get stuck?", type: "textarea",
        placeholder: "Waiting on the architect RFI for 3 days. Crew sat idle Tuesday morning...",
      },
      {
        id: "q3", label: "VOLUME",
        text: "How many emails/day? Phone calls?", type: "text",
        placeholder: "60 emails, 25 calls",
      },
      {
        id: "q4", label: "PAPERWORK",
        text: "Who creates the most paperwork? How long does it take?", type: "text",
        placeholder: "Office manager, ~3 hours/day on invoices and compliance docs",
      },
      {
        id: "q5", label: "LONGEST PROCESS",
        text: "What process takes the longest?", type: "textarea",
        placeholder: "Monthly billing — we gather timecards from each crew, verify, enter into QB...",
      },
      {
        id: "q6", label: "BIDS",
        text: "How many bids/week? Hours each?", type: "text",
        placeholder: "4 bids/week, ~6 hours each",
      },
      {
        id: "q7", label: "MEETINGS",
        text: "How many meetings/week? Avg length? Attendees?", type: "text",
        placeholder: "8 meetings/week, 45 min avg, 6 attendees",
      },
    ],
  },
  {
    id: "human_dna",
    title: "Human DNA",
    subtitle: "The people who make it run",
    questions: [
      {
        id: "q1", label: "KEY EMPLOYEE",
        text: "Tell me about a key employee. Role, and decisions they can make?", type: "textarea",
        placeholder: "Maria, lead PM. Can approve change orders under $5K, schedules crews, signs off on invoices...",
      },
      {
        id: "q2", label: "REPETITIVE",
        text: "What do they do that feels repetitive?", type: "textarea",
        placeholder: "Same status update email to 5 clients every Friday. Re-entering the same data in 3 systems...",
      },
      {
        id: "q3", label: "BREAKS",
        text: "If they disappeared — what breaks?", type: "textarea",
        placeholder: "Scheduling collapses. No one knows which crew is where. Client comms goes dark...",
      },
      {
        id: "q4", label: "TOOLS",
        text: "What software tools do they use daily?", type: "text",
        placeholder: "Procore, Outlook, Excel, WhatsApp, QuickBooks",
      },
      {
        id: "q5", label: "LOVE / HATE",
        text: "What do they love? What do they hate?", type: "textarea",
        placeholder: "Loves solving problems on-site. Hates data entry and the weekly report spreadsheet...",
      },
    ],
  },
  {
    id: "knowledge_dna",
    title: "Knowledge DNA",
    subtitle: "Where your institutional memory lives",
    questions: [
      {
        id: "q1", label: "KNOWLEDGE HOME",
        text: "Where does critical knowledge live?", type: "textarea",
        placeholder: "Mostly in Bob's head. Some in shared Google Drive folders. Vendor lists in a spreadsheet...",
      },
      {
        id: "q2", label: "TRIBAL",
        text: "What exists ONLY in someone's head?", type: "textarea",
        placeholder: "Which subs are reliable for which job types. Pricing history. Client preferences...",
      },
      {
        id: "q3", label: "PLATFORMS",
        text: "What platforms hold important data?", type: "textarea",
        placeholder: "QuickBooks (financials), Procore (some projects), Google Drive (docs), physical filing cabinets...",
      },
      {
        id: "q4", label: "FIND A CONTRACT",
        text: "Find a contract from 2 years ago — how? How long?", type: "text",
        placeholder: "Ask Susan to dig through the filing cabinet. Takes 20-40 minutes if she's here.",
      },
    ],
  },
  {
    id: "comm_dna",
    title: "Communication DNA",
    subtitle: "How information moves (or stalls)",
    questions: [
      {
        id: "q1", label: "JOB ASSIGNMENT",
        text: "How are jobs assigned?", type: "text",
        placeholder: "PM calls the crew foreman the night before. Sometimes a group text.",
      },
      {
        id: "q2", label: "EMERGENCIES",
        text: "How are emergencies handled? Who's called first?", type: "textarea",
        placeholder: "Site super calls PM, PM calls owner. Owner decides. Response time: 2-4 hours.",
      },
      {
        id: "q3", label: "BOTTLENECK",
        text: "Where do approvals stall? Who's the bottleneck?", type: "textarea",
        placeholder: "Change orders sit on owner's desk for days. He travels and doesn't check email.",
      },
      {
        id: "q4", label: "MEETING DOCS",
        text: "How are meetings documented?", type: "text",
        placeholder: "Someone takes notes in a notebook. Sometimes. Action items rarely tracked.",
      },
      {
        id: "q5", label: "FORGOTTEN",
        text: "Who gets forgotten in communications?", type: "text",
        placeholder: "Field crews find out about changes late. Suppliers aren't told about spec changes.",
      },
    ],
  },
  {
    id: "financial_dna",
    title: "Financial DNA",
    subtitle: "Where money is made, tracked, and lost",
    questions: [
      {
        id: "q1", label: "LEADS / CAC",
        text: "Where do leads come from? Approx CAC?", type: "text",
        placeholder: "Mostly referrals, some Google. CAC ~$200 per acquired job.",
      },
      {
        id: "q2", label: "MARGINS",
        text: "Profit margin on best service? Worst?", type: "text",
        placeholder: "Roof replacement: 35% margin. Repairs: 12% margin.",
      },
      {
        id: "q3", label: "INVOICING",
        text: "Walk through invoicing. How many/month? Time to paid?", type: "textarea",
        placeholder: "30 invoices/month, manual in QB. Avg 45 days to paid. Some stretch to 75.",
      },
      {
        id: "q4", label: "MONEY LOST",
        text: "Where do you lose money?", type: "textarea",
        placeholder: "Change orders not tracked. Rework from miscommunication. Discounted to keep clients happy.",
      },
      {
        id: "q5", label: "PROFITABLE SERVICE",
        text: "Most/least profitable service?", type: "text",
        placeholder: "Most: commercial flat roof. Least: emergency leak repair.",
      },
      {
        id: "q6", label: "RECURRING",
        text: "Recurring revenue? What %?", type: "text",
        placeholder: "Maintenance contracts: ~15% of revenue is recurring.",
      },
      {
        id: "q7", label: "REPORTS",
        text: "What reports do you wish you had?", type: "textarea",
        placeholder: "Real-time job profitability. Crew utilization. Cash flow forecast. Lead source ROI.",
      },
    ],
  },
];

// ──────────────────────────────────────────────────────────────────────────────
// FLATTEN QUESTIONS
// ──────────────────────────────────────────────────────────────────────────────

function flattenQuestions(stages: Stage[]): FlatQuestion[] {
  const flat: FlatQuestion[] = [];
  let globalIndex = 0;
  stages.forEach((stage, stageIndex) => {
    stage.questions.forEach((q, questionIndex) => {
      flat.push({
        stageIndex,
        stageId: stage.id,
        stageTitle: stage.title,
        questionIndex,
        questionId: q.id,
        label: q.label,
        text: q.text,
        type: q.type,
        placeholder: q.placeholder,
        options: q.options,
        globalIndex: globalIndex++,
      });
    });
  });
  return flat;
}

const TOTAL_QUESTIONS = STAGES.reduce((s, st) => s + st.questions.length, 0);
const FLAT_QUESTIONS = flattenQuestions(STAGES);

// ──────────────────────────────────────────────────────────────────────────────
// ANSWER KEY HELPERS
// ──────────────────────────────────────────────────────────────────────────────

function makeAnswerKey(q: FlatQuestion): string {
  return `${q.stageId}_${q.questionId}`;
}

function countAnswered(answers: Record<string, string>): number {
  return FLAT_QUESTIONS.filter((q) => {
    const v = answers[makeAnswerKey(q)];
    return v !== undefined && v !== "";
  }).length;
}

// ──────────────────────────────────────────────────────────────────────────────
// STAGE ICONS
// ──────────────────────────────────────────────────────────────────────────────

const STAGE_ICONS = ["🏢", "🧬", "⚙️", "👥", "🧠", "📡", "💰"];

// ──────────────────────────────────────────────────────────────────────────────
// BLUEPRINT WIZARD COMPONENT
// ──────────────────────────────────────────────────────────────────────────────

export default function BlueprintWizard({
  onComplete,
}: {
  onComplete: (answers: Record<string, string>) => void;
}) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [direction, setDirection] = useState<"forward" | "back">("forward");
  const [animating, setAnimating] = useState(false);
  const inputRef = useRef<HTMLInputElement | HTMLTextAreaElement>(null);

  const currentQuestion = FLAT_QUESTIONS[currentIndex];
  const answerKey = makeAnswerKey(currentQuestion);
  const currentValue = answers[answerKey] ?? "";
  const progress = ((currentIndex + 1) / TOTAL_QUESTIONS) * 100;
  const isLastQuestion = currentIndex === TOTAL_QUESTIONS - 1;
  const answeredCount = useMemo(() => countAnswered(answers), [answers]);

  // Focus the input when question changes
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.focus();
    }
  }, [currentIndex]);

  // ── Navigation ──────────────────────────────────────────────────────────

  const goNext = useCallback(() => {
    if (currentIndex < TOTAL_QUESTIONS - 1) {
      setDirection("forward");
      setAnimating(true);
      setTimeout(() => {
        setCurrentIndex((i) => i + 1);
        setAnimating(false);
      }, 200);
    }
  }, [currentIndex]);

  const goBack = useCallback(() => {
    if (currentIndex > 0) {
      setDirection("back");
      setAnimating(true);
      setTimeout(() => {
        setCurrentIndex((i) => i - 1);
        setAnimating(false);
      }, 200);
    }
  }, [currentIndex]);

  const handleFinish = useCallback(() => {
    // Build final answers object including all questions
    const finalAnswers: Record<string, string> = { ...answers };
    // Add current value if not yet saved
    if (currentValue) {
      finalAnswers[answerKey] = currentValue;
    }
    onComplete(finalAnswers);
  }, [answers, answerKey, currentValue, onComplete]);

  const jumpToStage = useCallback(
    (stageIndex: number) => {
      // Only jump to completed or current stages
      const target = FLAT_QUESTIONS.find((q) => q.stageIndex === stageIndex);
      if (target && target.globalIndex <= currentIndex) {
        setDirection(target.globalIndex < currentIndex ? "back" : "forward");
        setAnimating(true);
        setTimeout(() => {
          setCurrentIndex(target.globalIndex);
          setAnimating(false);
        }, 200);
      }
    },
    [currentIndex],
  );

  // ── Value change ────────────────────────────────────────────────────────

  const handleValueChange = useCallback(
    (value: string) => {
      setAnswers((prev) => ({ ...prev, [answerKey]: value }));
    },
    [answerKey],
  );

  const handleSelectChange = useCallback(
    (value: string | null) => {
      if (!value) return;
      setAnswers((prev) => ({ ...prev, [answerKey]: value }));
      // Auto-advance on select/single choice
      if (!isLastQuestion) {
        setTimeout(() => goNext(), 300);
      }
    },
    [answerKey, goNext, isLastQuestion],
  );

  const handleSingleSelect = useCallback(
    (value: string) => {
      setAnswers((prev) => ({ ...prev, [answerKey]: value }));
      // Auto-advance after a brief pause to show selection
      if (!isLastQuestion) {
        setTimeout(() => goNext(), 400);
      }
    },
    [answerKey, goNext, isLastQuestion],
  );

  // ── Keyboard ────────────────────────────────────────────────────────────

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        if (isLastQuestion) {
          handleFinish();
        } else {
          goNext();
        }
      }
    },
    [goNext, handleFinish, isLastQuestion],
  );

  // ── Get current stage index for dot indicator ───────────────────────────

  const currentStageIndex = currentQuestion.stageIndex;

  // ── Render ──────────────────────────────────────────────────────────────

  return (
    <div className="mx-auto w-full max-w-2xl px-4 py-8">
      {/* ── Gradient Header ──────────────────────────────────────────── */}
      <div className="mb-8 text-center">
        <div
          className="mx-auto mb-4 inline-flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-950/40 px-4 py-1.5"
        >
          <Sparkles className="size-3.5 text-emerald-400" />
          <span className="text-xs font-semibold tracking-wider text-emerald-400 uppercase">
            Digital Twin Assessment
          </span>
        </div>
        <h1 className="bg-gradient-to-r from-emerald-400 via-indigo-400 to-violet-400 bg-clip-text text-3xl font-extrabold tracking-tight text-transparent sm:text-4xl">
          Build Your Digital Twin
        </h1>
        <p className="mt-2 text-sm text-zinc-400">
          {TOTAL_QUESTIONS} questions across 7 DNA stages to map your
          operations
        </p>
      </div>

      {/* ── Progress Bar ─────────────────────────────────────────────── */}
      <div className="mb-3 space-y-1.5">
        <Progress
          value={progress}
          className="[&_[data-slot=progress-track]]:h-1.5 [&_[data-slot=progress-track]]:rounded-full [&_[data-slot=progress-track]]:bg-zinc-800"
        >
          <span
            data-slot="progress-indicator"
            className="block h-full rounded-full bg-gradient-to-r from-emerald-500 via-indigo-500 to-violet-500 transition-all duration-500 ease-out"
            style={{ width: `${progress}%` }}
          />
        </Progress>
        <div className="flex justify-between text-xs text-zinc-500 font-mono tracking-wider">
          <span>
            Stage {currentStageIndex + 1} · {currentQuestion.stageTitle}
          </span>
          <span>
            Q{currentIndex + 1} of {TOTAL_QUESTIONS} ({answeredCount} answered)
          </span>
        </div>
      </div>

      {/* ── Stage Dots ───────────────────────────────────────────────── */}
      <div className="mb-6 flex items-center justify-center gap-2">
        {STAGES.map((stage, i) => {
          const isActive = i === currentStageIndex;
          const isDone =
            i < currentStageIndex ||
            (i === currentStageIndex &&
              FLAT_QUESTIONS.filter((q) => q.stageIndex === i).every(
                (q) => answers[makeAnswerKey(q)],
              ));
          const canJump = i <= currentStageIndex;

          return (
            <button
              key={stage.id}
              type="button"
              disabled={!canJump}
              onClick={() => jumpToStage(i)}
              title={stage.title}
              className={cn(
                "group flex flex-col items-center gap-1 transition-all",
                canJump ? "cursor-pointer" : "cursor-default",
              )}
            >
              <span
                className={cn(
                  "flex size-7 items-center justify-center rounded-full text-xs transition-all duration-300",
                  isActive &&
                    "bg-gradient-to-br from-emerald-500 to-emerald-600 text-black shadow-lg shadow-emerald-500/25",
                  isDone &&
                    !isActive &&
                    "bg-emerald-600/60 text-emerald-200",
                  !isDone &&
                    !isActive &&
                    "bg-zinc-800 text-zinc-500",
                )}
              >
                {isDone && !isActive ? (
                  <Check className="size-3" />
                ) : (
                  STAGE_ICONS[i]
                )}
              </span>
              <span
                className={cn(
                  "hidden text-[10px] font-medium uppercase tracking-widest transition-colors sm:block",
                  isActive && "text-emerald-400",
                  isDone && !isActive && "text-emerald-600",
                  !isDone && !isActive && "text-zinc-600",
                )}
              >
                {stage.title.split(" ")[0]}
              </span>
            </button>
          );
        })}
      </div>

      {/* ── Question Card ────────────────────────────────────────────── */}
      <Card
        className={cn(
          "relative overflow-hidden border-zinc-800 bg-zinc-900/80 backdrop-blur transition-all duration-200",
          animating &&
            (direction === "forward"
              ? "-translate-x-4 opacity-0"
              : "translate-x-4 opacity-0"),
        )}
      >
        {/* Card gradient accent top */}
        <div className="absolute top-0 left-0 right-0 h-0.5 bg-gradient-to-r from-emerald-500 via-indigo-500 to-violet-500" />

        <CardHeader className="space-y-1 pb-3">
          <div className="flex items-center gap-2">
            <Badge
              variant="outline"
              className="border-emerald-500/30 bg-emerald-950/30 text-emerald-400"
            >
              STAGE {currentStageIndex + 1}
            </Badge>
            <span className="text-xs text-zinc-500">
              {currentQuestion.stageTitle}
            </span>
          </div>
          <CardTitle className="text-lg font-bold text-zinc-100">
            <span className="block text-xs font-semibold tracking-[0.12em] text-emerald-400 uppercase">
              {currentQuestion.label}
            </span>
          </CardTitle>
          <CardDescription className="text-base text-zinc-200">
            {currentQuestion.text}
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-4 pb-6">
          {/* Question input */}
          <div onKeyDown={handleKeyDown}>
            {/* TEXT INPUT */}
            {(currentQuestion.type === "text" ||
              currentQuestion.type === "textarea") && (
              <>
                {currentQuestion.type === "text" ? (
                  <Input
                    ref={inputRef as React.Ref<HTMLInputElement>}
                    value={currentValue}
                    onChange={(e) => handleValueChange(e.target.value)}
                    placeholder={currentQuestion.placeholder}
                    className="h-11 border-zinc-700 bg-zinc-800/50 text-zinc-100 placeholder:text-zinc-500 focus-visible:border-emerald-500 focus-visible:ring-emerald-500/20"
                  />
                ) : (
                  <Textarea
                    ref={inputRef as React.Ref<HTMLTextAreaElement>}
                    value={currentValue}
                    onChange={(e) => handleValueChange(e.target.value)}
                    placeholder={currentQuestion.placeholder}
                    rows={4}
                    className="min-h-[100px] resize-y border-zinc-700 bg-zinc-800/50 text-zinc-100 placeholder:text-zinc-500 focus-visible:border-emerald-500 focus-visible:ring-emerald-500/20"
                  />
                )}
              </>
            )}

            {/* SELECT INPUT */}
            {currentQuestion.type === "select" && (
              <Select
                value={currentValue}
                onValueChange={handleSelectChange}
              >
                <SelectTrigger
                  className="h-11 w-full border-zinc-700 bg-zinc-800/50 text-zinc-100 focus-visible:border-emerald-500 focus-visible:ring-emerald-500/20 [&_[data-slot=select-value]]:text-zinc-100"
                  size="default"
                >
                  <SelectValue placeholder="Select an option..." />
                </SelectTrigger>
                <SelectContent className="border-zinc-700 bg-zinc-900 text-zinc-100">
                  {currentQuestion.options?.map((opt) => (
                    <SelectItem
                      key={opt.value}
                      value={opt.value}
                      className="focus:bg-emerald-950/50 focus:text-emerald-300"
                    >
                      {opt.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}

            {/* SINGLE (RADIO) INPUT */}
            {currentQuestion.type === "single" && (
              <div className="flex flex-col gap-2">
                {currentQuestion.options?.map((opt) => (
                  <button
                    key={opt.value}
                    type="button"
                    onClick={() => handleSingleSelect(opt.value)}
                    className={cn(
                      "flex items-center gap-3 rounded-lg border px-4 py-3 text-left text-sm transition-all",
                      currentValue === opt.value
                        ? "border-emerald-500 bg-emerald-950/40 text-emerald-300 shadow-[0_0_15px_rgba(16,185,129,0.1)]"
                        : "border-zinc-700 bg-zinc-800/40 text-zinc-300 hover:border-zinc-600 hover:bg-zinc-800",
                    )}
                  >
                    <span
                      className={cn(
                        "flex size-5 shrink-0 items-center justify-center rounded-full border-2 transition-all",
                        currentValue === opt.value
                          ? "border-emerald-500 bg-emerald-500"
                          : "border-zinc-600",
                      )}
                    >
                      {currentValue === opt.value && (
                        <span className="size-2 rounded-full bg-black" />
                      )}
                    </span>
                    {opt.label}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Question counter hint */}
          <div className="flex items-center justify-between">
            <span className="text-xs font-mono text-zinc-600">
              Q{currentIndex + 1}/{TOTAL_QUESTIONS}
            </span>
            {currentQuestion.type === "text" && (
              <span className="text-xs text-zinc-600">
                Press Enter ↵ to continue
              </span>
            )}
          </div>
        </CardContent>
      </Card>

      {/* ── Navigation Buttons ───────────────────────────────────────── */}
      <div className="mt-6 flex items-center justify-between gap-3">
        <Button
          variant="outline"
          onClick={goBack}
          disabled={currentIndex === 0}
          className="border-zinc-700 bg-zinc-800/50 text-zinc-300 hover:bg-zinc-700 hover:text-zinc-100 disabled:opacity-30"
        >
          <ArrowLeft className="size-4" />
          Back
        </Button>

        {isLastQuestion ? (
          <Button
            onClick={handleFinish}
            className="bg-gradient-to-r from-emerald-500 to-emerald-600 text-black font-semibold shadow-lg shadow-emerald-500/20 hover:from-emerald-400 hover:to-emerald-500 hover:shadow-emerald-500/30 transition-all"
          >
            <Check className="size-4" />
            Finish Blueprint
          </Button>
        ) : (
          <Button
            onClick={goNext}
            className="bg-gradient-to-r from-indigo-500 to-violet-500 text-white font-semibold shadow-lg shadow-indigo-500/20 hover:from-indigo-400 hover:to-violet-400 transition-all"
          >
            Next
            <ArrowRight className="size-4" />
          </Button>
        )}
      </div>

      {/* ── Stage summary footer ─────────────────────────────────────── */}
      <div className="mt-6 text-center">
        <p className="text-xs text-zinc-600">
          {STAGES.map((s, i) => (
            <span
              key={s.id}
              className={cn(
                "mx-0.5 inline-block h-1 w-6 rounded-full transition-all",
                i === currentStageIndex
                  ? "bg-emerald-500"
                  : i < currentStageIndex
                    ? "bg-emerald-700"
                    : "bg-zinc-800",
              )}
            />
          ))}
        </p>
      </div>
    </div>
  );
}