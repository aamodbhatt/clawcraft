"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { CalendarClock, Clock3, PlayCircle, Sparkles, WandSparkles } from "lucide-react";

import { EmptyStateIllustration } from "@/components/illustrations";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SectionHeader } from "@/components/ui/section-header";
import { useToast } from "@/components/ui/toast-provider";
import { getActivity, getAgents, getRuns, getScheduledPosts, runAgentTask, tryDemo } from "@/lib/api";
import { ActivityEvent, Agent, ScheduledPost, TaskRun } from "@/lib/types";

function statusBadge(status: string) {
  if (status === "running") return <Badge variant="accent">Running</Badge>;
  if (status === "killed") return <Badge variant="danger">Paused</Badge>;
  return <Badge variant="neutral">Idle</Badge>;
}

function shortDate(value?: string) {
  if (!value) return "No runs yet";
  return new Date(value).toLocaleString();
}

export function DashboardPage() {
  const { pushToast } = useToast();
  const [agents, setAgents] = useState<Agent[]>([]);
  const [runs, setRuns] = useState<TaskRun[]>([]);
  const [activity, setActivity] = useState<ActivityEvent[]>([]);
  const [scheduledPosts, setScheduledPosts] = useState<ScheduledPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [bootstrapping, setBootstrapping] = useState(false);

  const selectedAgent = agents[0] ?? null;
  const latestRun = runs[0];

  async function refresh() {
    setLoading(true);
    try {
      const fetchedAgents = await getAgents();
      setAgents(fetchedAgents);

      if (!fetchedAgents[0]) {
        setRuns([]);
        setActivity([]);
        setScheduledPosts([]);
        return;
      }

      const agentId = fetchedAgents[0].id;
      const [fetchedRuns, fetchedActivity, fetchedScheduled] = await Promise.all([
        getRuns(agentId),
        getActivity(agentId),
        getScheduledPosts(agentId),
      ]);
      setRuns(fetchedRuns);
      setActivity(fetchedActivity);
      setScheduledPosts(fetchedScheduled);
    } catch (error) {
      pushToast({
        variant: "error",
        title: "Unable to load dashboard",
        description: error instanceof Error ? error.message : "Please refresh and retry.",
      });
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  useEffect(() => {
    if (!selectedAgent) return;
    const source = new EventSource(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/activity/${selectedAgent.id}/stream`);
    source.onmessage = (event) => {
      const payload = JSON.parse(event.data) as ActivityEvent;
      setActivity((current) => [...current.slice(-60), payload]);
    };
    source.onerror = () => source.close();
    return () => source.close();
  }, [selectedAgent?.id]);

  const summary = useMemo(() => {
    const payload = latestRun?.output_payload ?? {};
    const weeklyPlan = typeof payload.weekly_plan === "object" && payload.weekly_plan ? payload.weekly_plan as Record<string, unknown> : {};
    const days = Array.isArray(weeklyPlan.days) ? weeklyPlan.days as Array<Record<string, unknown>> : [];
    const assetsCreated = days.length * 3;
    return {
      assetsCreated,
      scheduled: scheduledPosts.length,
      lastRun: shortDate(latestRun?.ended_at),
      humanSummary: typeof payload.summary === "string" ? payload.summary : "No summary yet. Start your first run.",
    };
  }, [latestRun, scheduledPosts.length]);

  const checklist = [
    { label: "Install your worker", done: Boolean(selectedAgent) },
    { label: "Generate your week", done: runs.some((run) => run.task_type === "generate-week" && run.status === "completed") },
    { label: "Review and schedule output", done: scheduledPosts.length > 0 },
  ];

  async function handleTryDemo() {
    setBootstrapping(true);
    try {
      await tryDemo("creator economy", "slack");
      pushToast({ variant: "success", title: "Demo workspace ready", description: "Your worker generated an initial weekly pack." });
      await refresh();
    } catch (error) {
      pushToast({
        variant: "error",
        title: "Could not start demo",
        description: error instanceof Error ? error.message : "Retry in a few seconds.",
      });
    } finally {
      setBootstrapping(false);
    }
  }

  async function handleGenerateWeek() {
    if (!selectedAgent) {
      pushToast({ variant: "info", title: "Install a worker first", description: "Open onboarding and finish setup." });
      return;
    }
    setRunning(true);
    try {
      await runAgentTask(selectedAgent.id, "generate-week", {
        niche: "creator economy",
        demo_mode: selectedAgent.demo_mode,
        report_channel: "slack",
        send_summary: true,
      });
      pushToast({ variant: "success", title: "Week generated", description: "Results are ready for review." });
      await refresh();
    } catch (error) {
      pushToast({
        variant: "error",
        title: "Run failed",
        description: error instanceof Error ? error.message : "Please retry.",
      });
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="space-y-5">
      <Card className="overflow-hidden">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <Badge variant="accent">Home</Badge>
            <h1 className="mt-3">Run your Content Ops worker</h1>
            <p className="mt-1 max-w-2xl">
              One click drafts your weekly pack, schedules assets, and posts a summary. You stay in control with a live timeline.
            </p>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" onClick={handleTryDemo} disabled={bootstrapping}>
              <WandSparkles className="mr-2 h-4 w-4" />
              {bootstrapping ? "Preparing..." : "Try demo"}
            </Button>
            <Button onClick={handleGenerateWeek} disabled={running || !selectedAgent}>
              <PlayCircle className="mr-2 h-4 w-4" />
              {running ? "Generating..." : "Generate my week"}
            </Button>
          </div>
        </div>
      </Card>

      {!selectedAgent && !loading ? (
        <Card className="grid gap-4 md:grid-cols-[1fr_auto] md:items-center">
          <div>
            <SectionHeader
              title="No worker installed yet"
              description="Start with onboarding and you'll have demo outputs in under a minute."
            />
            <Link href="/onboarding" className="inline-flex">
              <Button>Install your first worker</Button>
            </Link>
          </div>
          <EmptyStateIllustration />
        </Card>
      ) : null}

      <section className="grid gap-4 md:grid-cols-4">
        <Card>
          <p className="text-xs uppercase tracking-[0.12em]">Current status</p>
          <div className="mt-2 flex items-center gap-2">
            {selectedAgent ? statusBadge(selectedAgent.status) : <Badge variant="neutral">Not installed</Badge>}
            {selectedAgent?.demo_mode ? <Badge variant="warning">Demo data</Badge> : null}
          </div>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-[0.12em]">Posts created</p>
          <p className="mt-2 text-2xl font-semibold text-text">{summary.assetsCreated}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-[0.12em]">Scheduled now</p>
          <p className="mt-2 text-2xl font-semibold text-text">{summary.scheduled}</p>
        </Card>
        <Card>
          <p className="text-xs uppercase tracking-[0.12em]">Last run</p>
          <p className="mt-2 text-sm font-medium text-text">{summary.lastRun}</p>
        </Card>
      </section>

      <section className="grid gap-4 lg:grid-cols-[1.1fr_1fr]">
        <Card>
          <SectionHeader
            title="Activity timeline"
            description="Live events from your worker execution."
            tip="Use this to explain trust and observability during demos."
            action={<Sparkles className="h-4 w-4 text-accent" />}
          />
          <div className="max-h-[24rem] space-y-2 overflow-y-auto pr-1">
            {activity.length === 0 ? (
              <p>Run Generate my week to populate this timeline.</p>
            ) : (
              <AnimatePresence initial={false}>
                {activity.slice(-24).map((event, idx) => (
                  <motion.div
                    key={`${event.created_at}-${idx}`}
                    initial={{ opacity: 0, x: -8 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -8 }}
                    className="grid grid-cols-[auto_1fr] gap-3 rounded-xl border border-border bg-panel-subtle p-3"
                  >
                    <div className="mt-1 h-2.5 w-2.5 rounded-full bg-accent/80" />
                    <div>
                      <p className="text-xs font-medium uppercase tracking-[0.08em] text-text">{event.topic}</p>
                      <p className="text-sm">{event.message}</p>
                    </div>
                  </motion.div>
                ))}
              </AnimatePresence>
            )}
          </div>
        </Card>

        <Card>
          <SectionHeader
            title="Today's results summary"
            description={summary.humanSummary}
            tip="Share this card in demos to quickly explain the run output."
          />
          <div className="space-y-2">
            {checklist.map((item) => (
              <div key={item.label} className="flex items-center justify-between rounded-xl border border-border bg-panel-subtle px-3 py-2">
                <div className="flex items-center gap-2">
                  <div className={`h-2.5 w-2.5 rounded-full ${item.done ? "bg-success" : "bg-border"}`} />
                  <p className="text-sm text-text">{item.label}</p>
                </div>
                <Badge variant={item.done ? "success" : "neutral"}>{item.done ? "Done" : "Next"}</Badge>
              </div>
            ))}
          </div>
          <div className="mt-4 flex gap-2">
            <Link href="/results" className="inline-flex">
              <Button variant="secondary">Review content</Button>
            </Link>
            <Link href="/schedule" className="inline-flex">
              <Button variant="ghost">
                <CalendarClock className="mr-2 h-4 w-4" />
                Open queue
              </Button>
            </Link>
          </div>
        </Card>
      </section>

      {loading ? (
        <Card>
          <div className="flex items-center gap-2">
            <Clock3 className="h-4 w-4 animate-pulse text-muted" />
            <p>Loading workspace...</p>
          </div>
        </Card>
      ) : null}
    </div>
  );
}
