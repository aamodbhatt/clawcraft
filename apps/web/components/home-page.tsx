"use client";

import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight, Bot, CheckCircle2, ChevronRight, Loader2, MessageSquare, Sparkles, Shield, Wrench, Clock3 } from "lucide-react";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { buildPlan, compileClaw, tryDemo } from "@/lib/api";
import { useToast } from "@/components/ui/toast-provider";

interface ProposedPlan {
    name: string;
    description: string;
    required_tools: string[];
    required_permissions: Record<string, boolean>;
    expected_outcomes: string[];
    recommended_schedule: string;
}

export function HomePage() {
    const router = useRouter();
    const { pushToast } = useToast();
    const [intent, setIntent] = useState("");
    const [status, setStatus] = useState<"idle" | "planning" | "reviewing" | "compiling" | "error">("idle");
    const [plan, setPlan] = useState<ProposedPlan | null>(null);
    const [errorMessage, setErrorMessage] = useState("");
    const [demoLoading, setDemoLoading] = useState(false);

    async function handleBuildPlan(e: React.FormEvent) {
        e.preventDefault();
        if (!intent.trim()) return;
        setStatus("planning");
        setErrorMessage("");

        try {
            const data = await buildPlan(intent);
            setPlan(data);
            setStatus("reviewing");
        } catch (error) {
            const message = error instanceof Error ? error.message : "Unable to build worker plan.";
            setErrorMessage(message);
            setStatus("error");
            pushToast({ variant: "error", title: "Plan generation failed", description: message });
        }
    }

    async function handleCompileClaw() {
        if (!plan) return;
        setStatus("compiling");
        setErrorMessage("");
        try {
            const agent = await compileClaw(plan);
            pushToast({ variant: "success", title: "Worker created", description: "Opening your worker dashboard." });
            router.push(`/claws/${agent.id}`);
        } catch (error) {
            const message = error instanceof Error ? error.message : "Unable to compile this worker.";
            setErrorMessage(message);
            setStatus("error");
            pushToast({ variant: "error", title: "Provisioning failed", description: message });
        }
    }

    async function handleTryDemo() {
        setDemoLoading(true);
        setErrorMessage("");
        try {
            const response = await tryDemo("creator economy", "slack");
            pushToast({ variant: "success", title: "Demo worker started", description: "Streaming a weekly generation run now." });
            router.push(`/claws/${response.agent.id}`);
        } catch (error) {
            const message = error instanceof Error ? error.message : "Unable to start demo mode.";
            setErrorMessage(message);
            pushToast({ variant: "error", title: "Demo launch failed", description: message });
        } finally {
            setDemoLoading(false);
        }
    }

    async function applyTemplate(templateIntent: string) {
        setIntent(templateIntent);
        setStatus("planning");
        setErrorMessage("");
        try {
            const data = await buildPlan(templateIntent);
            setPlan(data);
            setStatus("reviewing");
        } catch (error) {
            const message = error instanceof Error ? error.message : "Unable to build from template.";
            setErrorMessage(message);
            setStatus("error");
            pushToast({ variant: "error", title: "Template failed", description: message });
        }
    }

    return (
        <div className="flex flex-col items-center justify-center min-h-[80vh] px-4 space-y-12 py-8">
            {/* Hero & Chat Input */}
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="w-full max-w-3xl text-center"
            >
                <div className="inline-flex h-10 items-center justify-center rounded-3xl bg-accent/10 px-4 text-accent ring-1 ring-accent/20 mb-8">
                    <Sparkles className="h-5 w-5 mr-2" />
                    <span className="text-sm font-semibold tracking-wide">Clawcraft Builder</span>
                </div>
                <h1 className="text-4xl md:text-5xl lg:text-6xl font-extrabold tracking-tight text-text mb-6">
                    What do you need done today?
                </h1>
                <p className="text-lg md:text-xl text-muted max-w-2xl mx-auto mb-12">
                    Describe your problem in plain English. We'll design the perfect AI worker to solve it, and you keep full control.
                </p>
                <div className="mb-6 flex justify-center">
                    <Button
                        onClick={handleTryDemo}
                        disabled={demoLoading}
                        variant="outline"
                        className="rounded-2xl h-10 px-5 bg-panel/70"
                    >
                        {demoLoading ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : null}
                        {demoLoading ? "Starting demo..." : "Try Demo Worker"}
                    </Button>
                </div>

                <form onSubmit={handleBuildPlan} className="relative group">
                    <div className="absolute -inset-1 rounded-[2.5rem] bg-gradient-to-r from-accent/40 via-purple-500/40 to-blue-500/40 opacity-30 blur-xl transition-all duration-500 group-hover:opacity-50" />
                    <div className="relative flex items-center bg-panel/80 backdrop-blur-3xl rounded-[2rem] p-2 border border-white/20 shadow-2xl">
                        <div className="pl-4 text-muted hidden sm:block">
                            <MessageSquare className="h-6 w-6" />
                        </div>
                        <input
                            type="text"
                            value={intent}
                            onChange={(e) => setIntent(e.target.value)}
                            placeholder="e.g. Find trending AI news on Reddit and draft daily LinkedIn posts..."
                            disabled={status !== "idle" && status !== "error"}
                            className="flex-1 bg-transparent px-4 py-4 text-lg text-text outline-none placeholder:text-muted/60 disabled:opacity-50 input-autofill-fix"
                            autoFocus
                        />
                        <Button
                            type="submit"
                            disabled={!intent.trim() || (status !== "idle" && status !== "error")}
                            className="rounded-3xl h-14 px-8 bg-text text-bg hover:bg-text/90 shadow-lg shrink-0 transition-transform active:scale-95"
                        >
                            {status === "planning" ? (
                                <Loader2 className="h-5 w-5 animate-spin" />
                            ) : (
                                <>
                                    Build Worker
                                    <ArrowRight className="ml-2 h-5 w-5" />
                                </>
                            )}
                        </Button>
                    </div>
                </form>

                <div className="mt-8 flex flex-wrap justify-center gap-2">
                    {["Manage my SEO blog posts", "Draft daily fitness tweets", "Research competitors"].map((suggestion) => (
                        <button
                            key={suggestion}
                            onClick={() => {
                                setIntent(suggestion);
                                // We don't auto-submit so the user can read it first
                            }}
                            className="text-xs md:text-sm px-4 py-2 rounded-2xl bg-white/5 border border-white/10 text-muted hover:text-text hover:bg-white/10 hover:border-white/20 transition-all font-medium"
                        >
                            "{suggestion}"
                        </button>
                    ))}
                </div>
            </motion.div>

            {/* Proposed Plan Preview */}
            <AnimatePresence>
                {['reviewing', 'compiling'].includes(status) && plan && (
                    <motion.div
                        initial={{ opacity: 0, y: 40, scale: 0.95 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, scale: 0.95 }}
                        className="w-full max-w-3xl glass-panel rounded-[2rem] p-6 md:p-8 border border-accent/20 shadow-[0_20px_40px_-15px_rgba(240,110,70,0.15)] relative overflow-hidden"
                    >
                        <div className="absolute top-0 right-0 p-8 opacity-5 pointer-events-none">
                            <Bot className="w-32 h-32 text-accent" />
                        </div>

                        <div className="relative z-10">
                            <div className="flex items-center gap-3 mb-2">
                                <span className="flex h-8 w-8 items-center justify-center rounded-full bg-accent text-white">
                                    <CheckCircle2 className="h-4 w-4" />
                                </span>
                                <span className="text-sm font-bold uppercase tracking-wider text-accent">Proposed Worker</span>
                            </div>

                            <h2 className="text-3xl font-bold text-text mb-3">{plan.name}</h2>
                            <p className="text-lg text-muted mb-8 leading-relaxed max-w-xl">{plan.description}</p>

                            <div className="grid md:grid-cols-2 gap-8 mb-8">
                                <div>
                                    <h4 className="flex items-center font-bold text-sm uppercase tracking-wider text-text mb-4">
                                        <Sparkles className="w-4 h-4 mr-2 text-accent" /> Outcomes to expect
                                    </h4>
                                    <ul className="space-y-3">
                                        {plan.expected_outcomes.map((outcome, i) => (
                                            <li key={i} className="flex items-start text-sm text-text/90">
                                                <ChevronRight className="w-4 h-4 mr-2 mt-0.5 text-accent/50 shrink-0" />
                                                <span>{outcome}</span>
                                            </li>
                                        ))}
                                    </ul>
                                </div>

                                <div className="space-y-6">
                                    <div>
                                        <h4 className="flex items-center font-bold text-sm uppercase tracking-wider text-text mb-3">
                                            <Shield className="w-4 h-4 mr-2 text-muted" /> Requested Access
                                        </h4>
                                        <div className="flex flex-wrap gap-2">
                                            {Object.entries(plan.required_permissions)
                                                .filter(([_, granted]) => granted)
                                                .map(([perm]) => (
                                                    <span key={perm} className="px-3 py-1 bg-white/5 border border-white/10 rounded-lg text-xs font-medium text-text capitalize">
                                                        {perm}
                                                    </span>
                                                ))}
                                        </div>
                                    </div>

                                    <div>
                                        <h4 className="flex items-center font-bold text-sm uppercase tracking-wider text-text mb-3">
                                            <Clock3 className="w-4 h-4 mr-2 text-muted" /> Schedule
                                        </h4>
                                        <p className="text-sm text-text/80 bg-white/5 px-4 py-2 rounded-xl inline-block border border-white/10">
                                            {plan.recommended_schedule}
                                        </p>
                                    </div>
                                </div>
                            </div>

                            <div className="pt-6 border-t border-white/10 flex items-center justify-between">
                                <p className="text-xs text-muted">
                                    Runs in approval mode by default. It won't publish anything without your permission.
                                </p>
                                <Button
                                    onClick={handleCompileClaw}
                                    disabled={status === "compiling"}
                                    className="rounded-2xl bg-accent hover:bg-accent/90 text-white shadow-lg h-12 px-8"
                                >
                                    {status === "compiling" ? <Loader2 className="h-5 w-5 animate-spin mr-2" /> : null}
                                    {status === "compiling" ? "Provisioning..." : "Create this Worker"}
                                </Button>
                            </div>
                        </div>
                    </motion.div>
                )}

                {status === "error" && (
                    <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-danger font-medium">
                        {errorMessage || "Something went wrong connecting to the AI architect. Please try your request again."}
                    </motion.p>
                )}
            </AnimatePresence>

            {/* Marketplace Row Placeholder */}
            <div className="w-full max-w-5xl mt-16 text-left">
                <h3 className="text-lg font-bold text-text mb-6">Or use a prebuilt template:</h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {[
                        { title: "Weekly Content Ops", desc: "Monitors niches and drafts 5 posts/week.", icon: Wrench, intent: "Find creator-economy trends and build 5 weekly posts plus one newsletter" },
                        { title: "SEO Competitor Scout", desc: "Scans top-ranking articles for missing gaps.", icon: Shield, intent: "Analyze top SEO competitors and recommend weekly content angles" },
                        { title: "Inbox Triage", desc: "Summarizes urgent emails to Slack matching rules.", icon: MessageSquare, intent: "Summarize urgent client updates and send daily highlights to Slack" }
                    ].map((template) => (
                        <button
                            key={template.title}
                            type="button"
                            onClick={() => applyTemplate(template.intent)}
                            className="glass-panel p-5 rounded-3xl text-left hover:scale-[1.02] transition-transform group border border-white/5 hover:border-accent/20"
                        >
                            <template.icon className="h-8 w-8 text-muted group-hover:text-accent mb-4 transition-colors" />
                            <h4 className="font-bold text-text mb-1">{template.title}</h4>
                            <p className="text-xs text-muted leading-relaxed">{template.desc}</p>
                        </button>
                    ))}
                </div>
            </div>
        </div>
    );
}
