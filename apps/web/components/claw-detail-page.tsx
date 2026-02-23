"use client";

import { useEffect, useMemo, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Clock3, PlayCircle, Settings, ShieldAlert, Sparkles, CheckCircle2, ChevronRight, XCircle, Send, RefreshCcw } from "lucide-react";
import Link from "next/link";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { SectionHeader } from "@/components/ui/section-header";
import { getAgent, getRuns, getActivity, runAgentTask } from "@/lib/api";
import { Agent, TaskRun, ActivityEvent } from "@/lib/types";
import { useToast } from "@/components/ui/toast-provider";

export function ClawDetailPage({ agentId }: { agentId: string }) {
    const { pushToast } = useToast();
    const [agent, setAgent] = useState<Agent | null>(null);
    const [runs, setRuns] = useState<TaskRun[]>([]);
    const [activity, setActivity] = useState<ActivityEvent[]>([]);
    const [loading, setLoading] = useState(true);
    const [running, setRunning] = useState(false);
    const [showAllResults, setShowAllResults] = useState(false);
    const [rewrites, setRewrites] = useState<Record<number, string>>({});
    const [approvals, setApprovals] = useState<Record<number, true>>({});
    const [chatInput, setChatInput] = useState("");
    const [chatPending, setChatPending] = useState(false);
    const [chatHistory, setChatHistory] = useState<Array<{ role: "user" | "agent"; text: string }>>([
        { role: "agent", text: "Ask me to regenerate a post or create hooks for your newsletter." },
    ]);

    const latestRun = runs[0];
    const isRunInFlight = useMemo(() => {
        if (!latestRun) return false;
        return latestRun.status === "queued" || latestRun.status === "running";
    }, [latestRun]);

    async function refreshAll(showLoader = false) {
        if (showLoader) setLoading(true);
        try {
            const [fetchedAgent, fetchedRuns, fetchedActivity] = await Promise.all([
                getAgent(agentId),
                getRuns(agentId),
                getActivity(agentId),
            ]);
            setAgent(fetchedAgent);
            setRuns(fetchedRuns);
            setActivity(fetchedActivity);
        } catch (e) {
            console.error("Failed to load claw", e);
        } finally {
            if (showLoader) setLoading(false);
        }
    }

    useEffect(() => {
        refreshAll(true);
    }, [agentId]);

    useEffect(() => {
        if (!isRunInFlight) return;
        const timer = window.setInterval(() => {
            refreshAll(false);
        }, 1800);
        return () => window.clearInterval(timer);
    }, [isRunInFlight, agentId]);

    async function waitForRunCompletion(runId: string): Promise<TaskRun | null> {
        for (let i = 0; i < 25; i += 1) {
            const fetchedRuns = await getRuns(agentId);
            setRuns(fetchedRuns);
            const target = fetchedRuns.find((entry) => entry.id === runId);
            if (target && (target.status === "completed" || target.status === "failed")) {
                return target;
            }
            await new Promise((resolve) => setTimeout(resolve, 1200));
        }
        return null;
    }

    async function handleRun() {
        if (!agent) return;
        setRunning(true);
        try {
            const task = await runAgentTask(agent.id, "generate-week", {
                niche: "creator economy",
                demo_mode: agent.demo_mode,
                send_summary: true
            });
            pushToast({ variant: "info", title: "Run started", description: "Generating your weekly content pack." });
            const completed = await waitForRunCompletion(task.id);
            await refreshAll(false);
            if (completed?.status === "failed") {
                pushToast({ variant: "error", title: "Run failed", description: completed.error || "Please retry." });
            } else if (completed?.status === "completed") {
                pushToast({ variant: "success", title: "Run completed", description: "New assets are ready for review." });
            }
        } catch (e) {
            console.error(e);
            pushToast({ variant: "error", title: "Unable to run worker", description: e instanceof Error ? e.message : "Retry." });
        } finally {
            setRunning(false);
        }
    }

    async function handleRegenerate(postNumber: number) {
        if (!agent) return;
        try {
            const run = await runAgentTask(agent.id, "chat-command", {
                instruction: `Regenerate post ${postNumber} in a harsher tone`,
                demo_mode: agent.demo_mode,
            });
            const completed = await waitForRunCompletion(run.id);
            await refreshAll(false);
            const payload = (completed?.output_payload ?? {}) as Record<string, unknown>;
            const rewritten = typeof payload.rewritten_post === "string" ? payload.rewritten_post : "";
            if (rewritten) {
                setRewrites((current) => ({ ...current, [postNumber]: rewritten }));
                pushToast({ variant: "success", title: `Post ${postNumber} regenerated` });
            } else {
                pushToast({ variant: "info", title: "No rewrite returned", description: "Try a different tone request." });
            }
        } catch (error) {
            pushToast({ variant: "error", title: "Regeneration failed", description: error instanceof Error ? error.message : "Retry." });
        }
    }

    function handleApprove(postNumber: number) {
        setApprovals((current) => ({ ...current, [postNumber]: true }));
        pushToast({ variant: "success", title: `Post ${postNumber} approved` });
    }

    async function handleChatSubmit(e: React.FormEvent) {
        e.preventDefault();
        if (!agent || !chatInput.trim() || chatPending) return;
        const prompt = chatInput.trim();
        setChatPending(true);
        setChatHistory((current) => [...current, { role: "user", text: prompt }]);
        setChatInput("");
        try {
            const run = await runAgentTask(agent.id, "chat-command", {
                instruction: prompt,
                demo_mode: agent.demo_mode,
            });
            const completed = await waitForRunCompletion(run.id);
            await refreshAll(false);
            const payload = (completed?.output_payload ?? {}) as Record<string, unknown>;
            const message = typeof payload.message === "string" ? payload.message : "I finished that update.";
            const hooks = Array.isArray(payload.hooks) ? `\n\n- ${payload.hooks.join("\n- ")}` : "";
            const rewrite = typeof payload.rewritten_post === "string" ? `\n\n${payload.rewritten_post}` : "";
            setChatHistory((current) => [...current, { role: "agent", text: `${message}${hooks}${rewrite}`.trim() }]);
        } catch (error) {
            setChatHistory((current) => [...current, { role: "agent", text: "I hit an error processing that request. Please retry." }]);
            pushToast({ variant: "error", title: "Chat action failed", description: error instanceof Error ? error.message : "Retry." });
        } finally {
            setChatPending(false);
        }
    }

    if (loading) {
        return (
            <div className="flex justify-center py-20">
                <Loader2 className="h-8 w-8 animate-spin text-accent" />
            </div>
        );
    }

    if (!agent) {
        return <div className="text-center py-20 text-text">Claw not found.</div>;
    }

    const payload = latestRun?.output_payload ?? {};
    const humanSummary = typeof payload.summary === "string" ? payload.summary : "No summary available for this run.";

    // Extract results for the Results-First view
    const weeklyPlan = typeof payload.weekly_plan === "object" && payload.weekly_plan ? payload.weekly_plan as any : null;
    const days = weeklyPlan?.days || [];
    const visibleDays = showAllResults ? days : days.slice(0, 3);

    return (
        <div className="space-y-6 pb-20">
            {/* Header Panel */}
            <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-panel p-6 md:p-8 rounded-[2rem]">
                <div className="flex flex-wrap items-start justify-between gap-6">
                    <div>
                        <div className="flex items-center gap-3 mb-3">
                            <Badge variant={agent.status === "running" ? "accent" : "neutral"}>
                                {agent.status === "running" ? "Running" : "Idle"}
                            </Badge>
                            {agent.approval_mode && (
                                <Badge variant="warning" className="bg-amber-500/10 text-amber-500 border-amber-500/20">
                                    <ShieldAlert className="w-3 h-3 mr-1" />
                                    Approval Required
                                </Badge>
                            )}
                        </div>
                        <h1 className="text-3xl font-bold tracking-tight text-text">{agent.name}</h1>
                        <p className="mt-2 text-base text-muted max-w-xl line-clamp-2">
                            Automating tasks based on your requests.
                        </p>
                    </div>
                    <div className="flex gap-3">
                        <Link href={`/claws/${agent.id}/settings`}>
                            <Button variant="outline" className="h-10 px-4">
                                <Settings className="w-4 h-4 mr-2" />
                                Configure
                            </Button>
                        </Link>
                        <Button variant="outline" className="h-10 px-4" onClick={() => refreshAll(false)}>
                            <RefreshCcw className="mr-2 h-4 w-4" />
                            Refresh
                        </Button>
                        <Button onClick={handleRun} disabled={running || agent.status === "running"} className="h-10 px-6 bg-accent hover:bg-accent/90 text-white shadow-lg">
                            <PlayCircle className="mr-2 h-4 w-4" />
                            {running || isRunInFlight ? "Running..." : "Run Now"}
                        </Button>
                    </div>
                </div>
            </motion.div>

            <div className="grid lg:grid-cols-3 gap-6">
                {/* Results-First Review Column */}
                <div className="lg:col-span-2 space-y-6">
                    <SectionHeader title="Generated Results" description="Review and approve outputs produced by this Claw." />

                    {days.length === 0 ? (
                        <div className="glass-panel p-12 rounded-[2rem] text-center flex flex-col items-center">
                            <Sparkles className="h-8 w-8 mb-4 text-muted/50" />
                            <p className="text-text font-medium">No results pending review.</p>
                            <p className="text-sm text-muted mt-2 max-w-sm">Click "Run Now" to have your Claw generate new assets.</p>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            {visibleDays.map((day: any, i: number) => {
                                const postNumber = i + 1;
                                return (
                                <motion.div key={i} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.1 }} className="glass-panel p-5 rounded-3xl border-l-4 border-l-accent border-white/10 relative group hover:border-white/20 transition-all">
                                    <div className="flex justify-between items-start mb-3">
                                        <h3 className="font-bold text-text truncate pr-4">{day.theme || "Draft Post"}</h3>
                                        <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity absolute right-4 top-4">
                                            <button
                                                onClick={() => handleApprove(postNumber)}
                                                className="h-8 w-8 rounded-full bg-success/10 text-success flex items-center justify-center hover:bg-success/20 transition-colors"
                                            >
                                                <CheckCircle2 className="h-4 w-4" />
                                            </button>
                                            <button
                                                onClick={() => handleRegenerate(postNumber)}
                                                className="h-8 w-8 rounded-full bg-danger/10 text-danger flex items-center justify-center hover:bg-danger/20 transition-colors"
                                            >
                                                <XCircle className="h-4 w-4" />
                                            </button>
                                        </div>
                                    </div>
                                    <p className="text-sm text-muted line-clamp-2 leading-relaxed">{day.rationale || "Generated content waiting for review."}</p>
                                    {approvals[postNumber] ? (
                                        <p className="text-xs text-success mt-2">Approved</p>
                                    ) : null}
                                    {rewrites[postNumber] ? (
                                        <div className="mt-3 rounded-xl border border-border bg-panel-subtle p-3">
                                            <p className="text-xs uppercase tracking-[0.08em] text-muted mb-1">Regenerated Post {postNumber}</p>
                                            <p className="text-xs text-text whitespace-pre-wrap">{rewrites[postNumber]}</p>
                                        </div>
                                    ) : null}
                                </motion.div>
                                );
                            })}
                            <Button variant="outline" className="w-full h-12 rounded-2xl border-dashed" onClick={() => setShowAllResults((current) => !current)}>
                                {showAllResults ? "Show fewer assets" : "View all generated assets"} <ChevronRight className="w-4 h-4 ml-1" />
                            </Button>
                        </div>
                    )}
                </div>

                {/* Human Activity & Context Column */}
                <div className="space-y-6">
                    <div className="glass-panel p-6 rounded-[2rem]">
                        <h3 className="font-bold text-sm uppercase tracking-wider text-muted mb-4">What it just did</h3>
                        <p className="text-sm text-text/90 leading-relaxed border-l-2 border-accent/50 pl-4 py-1 italic">
                            "{humanSummary}"
                        </p>
                    </div>

                    <div className="glass-panel p-6 rounded-[2rem] flex flex-col h-[400px]">
                        <h3 className="font-bold text-sm uppercase tracking-wider text-muted mb-4 flex items-center">
                            <Clock3 className="w-4 h-4 mr-2" /> Live Timeline
                        </h3>
                        <div className="flex-1 overflow-y-auto space-y-3 custom-scrollbar pr-2">
                            {activity.slice(-15).reverse().map((event, idx) => (
                                <div key={idx} className="flex gap-3 items-start">
                                    <div className="mt-1.5 w-2 h-2 rounded-full bg-accent/40 shrink-0" />
                                    <div>
                                        <p className="text-xs text-text font-medium">{event.message}</p>
                                        <p className="text-[10px] text-muted/60 mt-0.5">{new Date(event.created_at).toLocaleTimeString()}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>

                    <div className="glass-panel p-6 rounded-[2rem]">
                        <h3 className="font-bold text-sm uppercase tracking-wider text-muted mb-3">Message the agent</h3>
                        <div className="space-y-2 max-h-44 overflow-y-auto pr-1">
                            {chatHistory.map((entry, idx) => (
                                <div key={idx} className={`rounded-xl px-3 py-2 text-xs whitespace-pre-wrap ${entry.role === "user" ? "bg-accent/10 text-text" : "bg-panel-subtle text-text/90"}`}>
                                    {entry.text}
                                </div>
                            ))}
                        </div>
                        <form onSubmit={handleChatSubmit} className="mt-3 flex gap-2">
                            <input
                                value={chatInput}
                                onChange={(event) => setChatInput(event.target.value)}
                                placeholder="Regenerate post 3 in a harsher tone"
                                className="flex-1 rounded-xl border border-border bg-panel px-3 py-2 text-xs outline-none focus:ring-1 focus:ring-accent"
                            />
                            <Button type="submit" className="h-9 px-3" disabled={chatPending}>
                                <Send className="h-4 w-4" />
                            </Button>
                        </form>
                    </div>
                </div>
            </div>
        </div>
    );
}

// Just an inline loader override for this file
function Loader2({ className }: { className?: string }) {
    return <Sparkles className={`animate-pulse ${className}`} />;
}
