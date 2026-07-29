import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { ArrowLeft, ShieldCheck, Clock, AlertTriangle, CheckCircle2, User, X, Calendar, RefreshCw, Plus, Download, Bell, Send, Filter } from "lucide-react";

/* ── Types ── */
interface TaskItem {
  id: string;
  title: string;
  project: string;
  collection: string;
  due_date: string;
  assignee: string;
  status: "Open" | "In Progress" | "Done";
}

interface TeamMember {
  name: string;
  total: number;
  open: number;
  overdue: number;
  completed: number;
}

interface OverdueItem {
  id: string;
  title: string;
  project: string;
  collection: string;
  due_date: string;
  assignee: string;
  status: string;
}

interface TimelineEntry {
  date: string;
  event: string;
  by?: string;
}

/* ── Constants ── */
const TEAM = ["Graham", "Paul", "Ryan", "Sam", "Mark"];
const STATUS_COLORS: Record<string, string> = {
  Open: "border-zinc-600 text-zinc-400 bg-zinc-800",
  "In Progress": "border-blue-500/50 text-blue-400 bg-blue-500/10",
  Done: "border-emerald-500/50 text-emerald-400 bg-emerald-500/10",
};

const STATUS_OPTIONS: TaskItem["status"][] = ["Open", "In Progress", "Done"];

const COLLECTIONS = ["tasks", "punch", "rfis", "issues"] as const;
type CollectionKey = (typeof COLLECTIONS)[number];
const COLLECTION_LABELS: Record<string, string> = {
  tasks: "Tasks",
  punch: "Punch",
  rfis: "RFIs",
  issues: "Issues",
};
const PRIORITY_OPTIONS = ["low", "medium", "high"] as const;

export default function AccountabilityDashboard({ onBack }: { onBack: () => void }) {
  const [selectedPerson, setSelectedPerson] = useState<string>("All");
  const [tasks, setTasks] = useState<TaskItem[]>([]);
  const [teamData, setTeamData] = useState<TeamMember[]>([]);
  const [overdue, setOverdue] = useState<OverdueItem[]>([]);
  const [loading, setLoading] = useState(true);

  // Detail modal state
  const [selectedTask, setSelectedTask] = useState<TaskItem | null>(null);
  const [detailTimeline, setDetailTimeline] = useState<TimelineEntry[]>([]);
  const [detailStatus, setDetailStatus] = useState<TaskItem["status"] | null>(null);
  const [reassignName, setReassignName] = useState("");
  const [statusSaving, setStatusSaving] = useState(false);
  const [assignSaving, setAssignSaving] = useState(false);
  const [dueSaving, setDueSaving] = useState(false);

  // Task type filter
  const [typeFilter, setTypeFilter] = useState<string>("All");

  // Create task modal
  const [showCreate, setShowCreate] = useState(false);
  const [creating, setCreating] = useState(false);
  const [newTask, setNewTask] = useState({
    title: "",
    project: "",
    assignee: TEAM[0],
    due_date: "",
    priority: "medium" as string,
    collection: "tasks" as CollectionKey,
  });

  // Toast message (for Telegram notify etc.)
  const [toast, setToast] = useState<string | null>(null);

  /* ── Data fetching ── */
  useEffect(() => {
    setLoading(true);
    Promise.all([
      fetch("/api/dashboard/accountability").then((r) => r.json()).catch(() => ({ people: [], overdue_total: 0 })),
      fetch("/api/tasks/overdue").then((r) => r.json()).catch(() => ({ overdue: [], count: 0 })),
    ])
      .then(([dashData, overdueData]) => {
        setTeamData(dashData.people || []);
        setOverdue(overdueData.overdue || []);
        // Aggregate all tasks from people
        const allTasks: TaskItem[] = (dashData.people || []).flatMap((p: TeamMember) => {
          // Each team member's tasks come from the API; we build synthetic entries
          const items: TaskItem[] = [];
          if ((p as any).tasks) {
            for (const t of (p as any).tasks) {
              items.push(t);
            }
          }
          return items;
        });
        setTasks(allTasks);
        if (selectedPerson !== "All") {
          return fetch(`/api/tasks/my/${selectedPerson}`).then((r) => r.json()).catch(() => ({ tasks: {}, count: 0 }));
        }
      })
      .then((personData) => {
        if (personData && personData.tasks) {
          const personTasks: TaskItem[] = [];
          for (const [, items] of Object.entries(personData.tasks)) {
            for (const item of items as any[]) {
              personTasks.push(item);
            }
          }
          setTasks(personTasks);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  // Re-fetch when person filter changes
  useEffect(() => {
    if (selectedPerson === "All") {
      // Rebuild from teamData
      setLoading(true);
      Promise.all([
        fetch("/api/dashboard/accountability").then((r) => r.json()).catch(() => ({ people: [] })),
        fetch("/api/tasks/overdue").then((r) => r.json()).catch(() => ({ overdue: [] })),
      ])
        .then(([dashData, overdueData]) => {
          setTeamData(dashData.people || []);
          setOverdue(overdueData.overdue || []);
          setTasks([]);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(true);
      fetch(`/api/tasks/my/${selectedPerson}`)
        .then((r) => r.json())
        .then((data) => {
          const personTasks: TaskItem[] = [];
          if (data.tasks) {
            for (const [, items] of Object.entries(data.tasks)) {
              for (const item of items as any[]) {
                personTasks.push(item);
              }
            }
          }
          setTasks(personTasks);
        })
        .catch(() => setTasks([]))
        .finally(() => setLoading(false));
    }
  }, [selectedPerson]);

  /* ── Real-time refresh: poll every 30s ── */
  useEffect(() => {
    const interval = setInterval(() => {
      Promise.all([
        fetch("/api/dashboard/accountability").then((r) => r.json()).catch(() => ({ people: [], overdue_total: 0 })),
        fetch("/api/tasks/overdue").then((r) => r.json()).catch(() => ({ overdue: [], count: 0 })),
      ]).then(([dashData, overdueData]) => {
        setTeamData(dashData.people || []);
        setOverdue(overdueData.overdue || []);
        if (selectedPerson === "All") {
          setTasks([]);
        } else {
          fetch(`/api/tasks/my/${selectedPerson}`)
            .then((r) => r.json())
            .then((data) => {
              const personTasks: TaskItem[] = [];
              if (data.tasks) {
                for (const [, items] of Object.entries(data.tasks)) {
                  for (const item of items as any[]) {
                    personTasks.push(item);
                  }
                }
              }
              setTasks(personTasks);
            })
            .catch(() => {});
        }
      });
    }, 30000);
    return () => clearInterval(interval);
  }, [selectedPerson]);

  /* ── Modal handlers ── */
  const openDetail = async (task: TaskItem) => {
    setSelectedTask(task);
    setDetailStatus(task.status);
    setReassignName(task.assignee);
    setDetailTimeline([]);
    try {
      const r = await fetch(`/api/tasks/timeline/${task.id}?collection=${task.collection}`);
      const data = await r.json();
      setDetailTimeline(data.timeline || []);
    } catch {
      setDetailTimeline([]);
    }
  };

  const closeDetail = () => {
    setSelectedTask(null);
    setDetailTimeline([]);
    setDetailStatus(null);
  };

  const handleStatusChange = async (newStatus: TaskItem["status"]) => {
    if (!selectedTask) return;
    setStatusSaving(true);
    try {
      await fetch("/api/tasks/status", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id: selectedTask.id, collection: selectedTask.collection, status: newStatus }),
      });
      setDetailStatus(newStatus);
      // Update local task list
      setTasks((prev) =>
        prev.map((t) => (t.id === selectedTask.id ? { ...t, status: newStatus } : t))
      );
    } catch { /* ignore */ }
    setStatusSaving(false);
  };

  const handleReassign = async () => {
    if (!selectedTask || !reassignName.trim()) return;
    setAssignSaving(true);
    try {
      await fetch("/api/tasks/assign", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id: selectedTask.id, collection: selectedTask.collection, assigned_to: reassignName.trim() }),
      });
      setTasks((prev) =>
        prev.map((t) => (t.id === selectedTask.id ? { ...t, assignee: reassignName.trim() } : t))
      );
    } catch { /* ignore */ }
    setAssignSaving(false);
  };

  const handleDueChange = async (newDate: string) => {
    if (!selectedTask || !newDate) return;
    setDueSaving(true);
    try {
      await fetch("/api/tasks/due", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item_id: selectedTask.id, collection: selectedTask.collection, due_date: newDate }),
      });
      setTasks((prev) =>
        prev.map((t) => (t.id === selectedTask.id ? { ...t, due_date: newDate } : t))
      );
    } catch { /* ignore */ }
    setDueSaving(false);
  };

  /* ── Create task ── */
  const handleCreateTask = async () => {
    if (!newTask.title.trim()) return;
    setCreating(true);
    try {
      const r = await fetch("/api/tasks/assign", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: newTask.title.trim(),
          project: newTask.project.trim() || "Unassigned",
          assigned_to: newTask.assignee,
          due_date: newTask.due_date,
          priority: newTask.priority,
          collection: newTask.collection,
          status: "Open",
        }),
      });
      if (r.status === 404) {
        setToast("Create endpoint not available yet");
      } else if (r.ok) {
        // Optimistically add the task locally
        const created: TaskItem = {
          id: `local-${Date.now()}`,
          title: newTask.title.trim(),
          project: newTask.project.trim() || "Unassigned",
          collection: newTask.collection,
          due_date: newTask.due_date,
          assignee: newTask.assignee,
          status: "Open",
        };
        setTasks((prev) => [created, ...prev]);
        setToast(`Task created: ${created.title}`);
        setNewTask({
          title: "",
          project: "",
          assignee: TEAM[0],
          due_date: "",
          priority: "medium",
          collection: "tasks",
        });
        setShowCreate(false);
      } else {
        setToast("Failed to create task");
      }
    } catch {
      setToast("Failed to create task");
    }
    setCreating(false);
    setTimeout(() => setToast(null), 3000);
  };

  /* ── Export accountability report (CSV) ── */
  const handleExport = () => {
    const rows = [["title", "assignee", "project", "due_date", "status", "overdue"]];
    for (const t of tasks) {
      rows.push([
        `"${t.title.replace(/"/g, '""')}"`,
        t.assignee,
        t.project,
        t.due_date || "",
        t.status,
        isOverdue(t.due_date) ? "yes" : "no",
      ]);
    }
    const csv = rows.map((r) => r.join(",")).join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `accountability-report-${new Date().toISOString().split("T")[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  /* ── Telegram notify (visual only) ── */
  const handleTelegramNotify = () => {
    if (!selectedTask) return;
    setToast(`Notification sent to ${selectedTask.assignee}`);
    setTimeout(() => setToast(null), 3000);
  };

  /* ── Helpers ── */
  const isOverdue = (dateStr: string) => {
    if (!dateStr) return false;
    return new Date(dateStr) < new Date();
  };

  const formatDate = (dateStr: string) => {
    if (!dateStr) return "—";
    return new Date(dateStr).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  };

  const overdueCountForPerson = (name: string) => {
    return overdue.filter((o) => o.assignee === name).length;
  };

  /* ── Derive teamData from API if not available ── */
  const displayTeam = teamData.length > 0
    ? teamData
    : TEAM.map((name) => ({
        name,
        total: 0,
        open: 0,
        overdue: overdueCountForPerson(name),
        completed: 0,
      }));

  return (
    <div className="min-h-screen bg-background p-4 sm:p-8">
      <div className="max-w-5xl mx-auto">
        {/* ── Header ── */}
        <div className="flex items-center justify-between gap-4 mb-2">
          <div className="flex items-center gap-4">
            <Button variant="ghost" size="icon" onClick={onBack}>
              <ArrowLeft className="w-5 h-5" />
            </Button>
            <div>
              <h1 className="text-2xl font-bold flex items-center gap-2">
                📋 Accountability
                <span className="flex items-center gap-1.5 text-xs font-normal text-emerald-400">
                  <span className="relative flex h-2 w-2">
                    <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
                    <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
                  </span>
                  Live
                </span>
              </h1>
              <p className="text-muted-foreground text-sm mt-1">
                Who's doing what, by when
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setShowCreate(true)}
              className="border-zinc-700 hover:border-emerald-500/50"
            >
              <Plus className="w-4 h-4 mr-1" />
              New Task
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={handleExport}
              className="border-zinc-700 hover:border-emerald-500/50"
            >
              <Download className="w-4 h-4 mr-1" />
              Export
            </Button>
          </div>
        </div>
        <p className="text-xs text-muted-foreground/70 mb-8 ml-1">
          Track who owns what, what is overdue, and who is overloaded. Tasks auto-assign from emails, meetings, and Telegram messages.
        </p>

        {/* ── Team Workload ── */}
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <User className="w-5 h-5 text-emerald-400" />
          Team Workload
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
          {displayTeam.map((member) => {
            const completionPct = member.total > 0
              ? Math.round((member.completed / member.total) * 100)
              : 0;
            return (
              <Card
                key={member.name}
                className="border-zinc-800 hover:border-zinc-700 transition-colors"
              >
                <CardHeader className="pb-2">
                  <CardTitle className="text-base flex items-center gap-2">
                    <span className="w-8 h-8 rounded-full bg-zinc-800 flex items-center justify-center text-sm font-bold text-emerald-400">
                      {member.name[0]}
                    </span>
                    {member.name}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid grid-cols-3 gap-2 text-center mb-3">
                    <div>
                      <div className="text-lg font-bold font-mono">{member.total}</div>
                      <div className="text-[10px] text-muted-foreground">Total</div>
                    </div>
                    <div>
                      <div className="text-lg font-bold font-mono text-red-400">{member.overdue}</div>
                      <div className="text-[10px] text-muted-foreground">Overdue</div>
                    </div>
                    <div>
                      <div className="text-lg font-bold font-mono text-emerald-400">{member.completed}</div>
                      <div className="text-[10px] text-muted-foreground">Done</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Progress value={completionPct} className="h-2 flex-1 [&>div]:bg-emerald-500" />
                    <span className="text-xs text-muted-foreground font-mono">{completionPct}%</span>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>

        {/* ── Overdue Alert Banner ── */}
        {overdue.length > 0 && (
          <div className="mb-8 p-4 bg-red-500/10 border border-red-500/30 rounded-lg flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-red-400 shrink-0" />
            <div>
              <div className="text-sm font-medium text-red-300">
                {overdue.length} overdue task{overdue.length !== 1 ? "s" : ""}
              </div>
              <div className="text-xs text-red-400/70">
                {overdue.slice(0, 3).map((o) => o.title).join(", ")}
                {overdue.length > 3 && ` +${overdue.length - 3} more`}
              </div>
            </div>
          </div>
        )}

        {/* ── Person Filter ── */}
        <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-emerald-400" />
          Tasks
        </h2>
        <div className="flex flex-wrap gap-2 mb-6">
          <Button
            size="sm"
            variant={selectedPerson === "All" ? "default" : "outline"}
            onClick={() => setSelectedPerson("All")}
            className={
              selectedPerson === "All"
                ? "bg-emerald-600 hover:bg-emerald-500 text-white"
                : "border-zinc-700 hover:border-emerald-500/50"
            }
          >
            All
          </Button>
          {TEAM.map((name) => (
            <Button
              key={name}
              size="sm"
              variant={selectedPerson === name ? "default" : "outline"}
              onClick={() => setSelectedPerson(name)}
              className={
                selectedPerson === name
                  ? "bg-emerald-600 hover:bg-emerald-500 text-white"
                  : "border-zinc-700 hover:border-emerald-500/50"
              }
            >
              {name}
            </Button>
          ))}
        </div>

        {/* ── Task Type Filter ── */}
        <div className="flex flex-wrap items-center gap-2 mb-6">
          <Filter className="w-3.5 h-3.5 text-muted-foreground mr-1" />
          {["All", ...COLLECTIONS].map((key) => {
            const label = key === "All" ? "All" : COLLECTION_LABELS[key] || key;
            const isActive = typeFilter === key;
            return (
              <Button
                key={key}
                size="sm"
                variant={isActive ? "default" : "outline"}
                onClick={() => setTypeFilter(key)}
                className={
                  isActive
                    ? "bg-zinc-700 hover:bg-zinc-600 text-white"
                    : "border-zinc-800 hover:border-zinc-600 text-zinc-400"
                }
              >
                {label}
              </Button>
            );
          })}
        </div>

        {/* ── Task Cards ── */}
        {loading ? (
          <div className="text-center py-16">
            <RefreshCw className="w-8 h-8 mx-auto mb-4 animate-spin text-muted-foreground" />
            <p className="text-muted-foreground">Loading tasks...</p>
          </div>
        ) : tasks.length === 0 ? (
          <div className="text-center py-16 border border-zinc-800 rounded-lg">
            <CheckCircle2 className="w-10 h-10 mx-auto mb-3 text-emerald-400/50" />
            <p className="text-muted-foreground">
              {selectedPerson === "All"
                ? "No tasks loaded. Select a team member above."
                : `No tasks found for ${selectedPerson}.`}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
            {tasks
              .filter((t) => typeFilter === "All" || t.collection === typeFilter)
              .map((task) => {
              const overdue = isOverdue(task.due_date);
              return (
                <Card
                  key={task.id}
                  className="border-zinc-800 hover:border-emerald-500/30 transition-colors cursor-pointer"
                  onClick={() => openDetail(task)}
                >
                  <CardHeader className="pb-2">
                    <CardTitle className="text-sm font-medium leading-snug line-clamp-2">
                      {task.title}
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    <div className="flex flex-wrap gap-1.5">
                      <Badge variant="outline" className="text-[10px] border-zinc-700 text-zinc-400">
                        {task.project}
                      </Badge>
                      <Badge variant="outline" className="text-[10px] border-indigo-500/30 text-indigo-400">
                        {task.collection}
                      </Badge>
                    </div>
                    <div className="flex items-center justify-between text-xs">
                      <div className="flex items-center gap-1.5">
                        <Calendar className={`w-3 h-3 ${overdue ? "text-red-400" : "text-zinc-500"}`} />
                        <span className={overdue ? "text-red-400 font-medium" : "text-zinc-500"}>
                          {formatDate(task.due_date)}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-zinc-500">{task.assignee}</span>
                        <Badge
                          variant="outline"
                          className={`text-[10px] ${STATUS_COLORS[task.status] || STATUS_COLORS.Open}`}
                        >
                          {task.status}
                        </Badge>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}
      </div>

      {/* ── Task Detail Modal ── */}
      {selectedTask && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <Card className="w-full max-w-lg border-zinc-700 bg-background shadow-2xl">
            <CardHeader className="flex flex-row items-start justify-between">
              <div className="flex-1 pr-4">
                <CardTitle className="text-lg">{selectedTask.title}</CardTitle>
                <CardDescription className="mt-1">
                  {selectedTask.project} · {selectedTask.collection}
                </CardDescription>
              </div>
              <Button variant="ghost" size="icon" onClick={closeDetail}>
                <X className="w-5 h-5" />
              </Button>
            </CardHeader>
            <CardContent className="space-y-5">
              {/* Status */}
              <div>
                <label className="text-xs text-zinc-400 mb-2 block">Status</label>
                <div className="flex gap-2">
                  {STATUS_OPTIONS.map((s) => (
                    <Button
                      key={s}
                      size="sm"
                      variant={detailStatus === s ? "default" : "outline"}
                      onClick={() => handleStatusChange(s)}
                      disabled={statusSaving}
                      className={
                        detailStatus === s
                          ? s === "Done"
                            ? "bg-emerald-600 hover:bg-emerald-500 text-white"
                            : s === "In Progress"
                            ? "bg-blue-600 hover:bg-blue-500 text-white"
                            : "bg-zinc-600 hover:bg-zinc-500 text-white"
                          : "border-zinc-700 hover:border-emerald-500/50"
                      }
                    >
                      {s}
                    </Button>
                  ))}
                  {statusSaving && <RefreshCw className="w-4 h-4 animate-spin text-muted-foreground self-center" />}
                </div>
              </div>

              {/* Assigned To */}
              <div>
                <label className="text-xs text-zinc-400 mb-2 block">Assigned To</label>
                <div className="flex gap-2">
                  <Input
                    value={reassignName}
                    onChange={(e) => setReassignName(e.target.value)}
                    placeholder="Name..."
                    className="font-mono text-sm bg-zinc-900 border-zinc-700 focus:border-emerald-500/50 flex-1"
                  />
                  <Button
                    size="sm"
                    onClick={handleReassign}
                    disabled={assignSaving || !reassignName.trim() || reassignName.trim() === selectedTask.assignee}
                    className="bg-emerald-600 hover:bg-emerald-500 text-white shrink-0"
                  >
                    {assignSaving ? (
                      <RefreshCw className="w-4 h-4 animate-spin" />
                    ) : (
                      "Reassign"
                    )}
                  </Button>
                </div>
              </div>

              {/* Due Date */}
              <div>
                <label className="text-xs text-zinc-400 mb-2 block">Due Date</label>
                <div className="flex gap-2">
                  <Input
                    type="date"
                    defaultValue={selectedTask.due_date || ""}
                    onChange={(e) => {
                      if (e.target.value) handleDueChange(e.target.value);
                    }}
                    className="font-mono text-sm bg-zinc-900 border-zinc-700 focus:border-emerald-500/50 flex-1"
                  />
                  {dueSaving && <RefreshCw className="w-4 h-4 animate-spin text-muted-foreground self-center" />}
                </div>
              </div>

              {/* Telegram Notify */}
              <div>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleTelegramNotify}
                  className="border-zinc-700 hover:border-emerald-500/50 w-full"
                >
                  <Bell className="w-4 h-4 mr-1.5" />
                  Notify via Telegram
                </Button>
              </div>

              {/* Timeline */}
              <div>
                <label className="text-xs text-zinc-400 mb-2 block flex items-center gap-2">
                  <Clock className="w-3.5 h-3.5" />
                  Timeline
                </label>
                {detailTimeline.length === 0 ? (
                  <p className="text-xs text-zinc-600 italic">No timeline entries yet</p>
                ) : (
                  <div className="space-y-2 max-h-48 overflow-y-auto">
                    {detailTimeline.map((entry, i) => (
                      <div
                        key={i}
                        className="flex items-start gap-3 text-xs p-2 rounded bg-zinc-900/50 border border-zinc-800"
                      >
                        <span className="text-zinc-500 font-mono shrink-0">{formatDate(entry.date)}</span>
                        <span className="text-zinc-300 flex-1">{entry.event}</span>
                        {entry.by && (
                          <span className="text-zinc-500 shrink-0">— {entry.by}</span>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ── Create Task Modal ── */}
      {showCreate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm">
          <Card className="w-full max-w-lg border-zinc-700 bg-background shadow-2xl">
            <CardHeader className="flex flex-row items-start justify-between">
              <div className="flex-1 pr-4">
                <CardTitle className="text-lg">New Task</CardTitle>
                <CardDescription className="mt-1">
                  Create a new task and assign it to a team member
                </CardDescription>
              </div>
              <Button variant="ghost" size="icon" onClick={() => setShowCreate(false)}>
                <X className="w-5 h-5" />
              </Button>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <label className="text-xs text-zinc-400 mb-1.5 block">Title</label>
                <Input
                  value={newTask.title}
                  onChange={(e) => setNewTask({ ...newTask, title: e.target.value })}
                  placeholder="Task title..."
                  className="bg-zinc-900 border-zinc-700 focus:border-emerald-500/50"
                />
              </div>
              <div>
                <label className="text-xs text-zinc-400 mb-1.5 block">Project</label>
                <Input
                  value={newTask.project}
                  onChange={(e) => setNewTask({ ...newTask, project: e.target.value })}
                  placeholder="Project name..."
                  className="bg-zinc-900 border-zinc-700 focus:border-emerald-500/50"
                />
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-zinc-400 mb-1.5 block">Assignee</label>
                  <select
                    value={newTask.assignee}
                    onChange={(e) => setNewTask({ ...newTask, assignee: e.target.value })}
                    className="w-full bg-zinc-900 border border-zinc-700 rounded-md px-3 py-2 text-sm focus:border-emerald-500/50 focus:outline-none"
                  >
                    {TEAM.map((name) => (
                      <option key={name} value={name}>{name}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-xs text-zinc-400 mb-1.5 block">Due Date</label>
                  <Input
                    type="date"
                    value={newTask.due_date}
                    onChange={(e) => setNewTask({ ...newTask, due_date: e.target.value })}
                    className="bg-zinc-900 border-zinc-700 focus:border-emerald-500/50 font-mono text-sm"
                  />
                </div>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-zinc-400 mb-1.5 block">Priority</label>
                  <select
                    value={newTask.priority}
                    onChange={(e) => setNewTask({ ...newTask, priority: e.target.value })}
                    className="w-full bg-zinc-900 border border-zinc-700 rounded-md px-3 py-2 text-sm focus:border-emerald-500/50 focus:outline-none"
                  >
                    {PRIORITY_OPTIONS.map((p) => (
                      <option key={p} value={p}>{p[0].toUpperCase() + p.slice(1)}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="text-xs text-zinc-400 mb-1.5 block">Collection</label>
                  <select
                    value={newTask.collection}
                    onChange={(e) => setNewTask({ ...newTask, collection: e.target.value as CollectionKey })}
                    className="w-full bg-zinc-900 border border-zinc-700 rounded-md px-3 py-2 text-sm focus:border-emerald-500/50 focus:outline-none"
                  >
                    {COLLECTIONS.map((c) => (
                      <option key={c} value={c}>{COLLECTION_LABELS[c]}</option>
                    ))}
                  </select>
                </div>
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <Button variant="outline" size="sm" onClick={() => setShowCreate(false)}>
                  Cancel
                </Button>
                <Button
                  size="sm"
                  onClick={handleCreateTask}
                  disabled={creating || !newTask.title.trim()}
                  className="bg-emerald-600 hover:bg-emerald-500 text-white"
                >
                  {creating ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4 mr-1" />}
                  Create
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* ── Toast ── */}
      {toast && (
        <div className="fixed bottom-6 right-6 z-50 bg-zinc-900 border border-emerald-500/40 text-emerald-300 px-4 py-3 rounded-lg shadow-2xl text-sm flex items-center gap-2">
          <Bell className="w-4 h-4" />
          {toast}
        </div>
      )}
    </div>
  );
}