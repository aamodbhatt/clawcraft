"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Sparkles, Plus, Loader2, PlayCircle, Settings, Box } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { getAgents } from "@/lib/api";
import { Agent } from "@/lib/types";

export function ClawsListPage() {
    const router = useRouter();
    const [agents, setAgents] = useState<Agent[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function load() {
            try {
                const fetchedAgents = await getAgents();
                setAgents(fetchedAgents);
            } catch (error) {
                console.error("Failed to load agents", error);
            } finally {
                setLoading(false);
            }
        }
        load();
    }, []);

    return (
        <div className="flex flex-col gap-6 py-8">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold tracking-tight text-text">My Claws</h1>
                    <p className="text-muted mt-2 text-sm">Monitor and manage your active AI workers.</p>
                </div>
                <Link href="/">
                    <Button className="rounded-2xl h-10 px-5 bg-text text-bg hover:bg-text/90 shadow-sm transition-all active:scale-[0.98]">
                        <Plus className="h-4 w-4 mr-2" />
                        Build new worker
                    </Button>
                </Link>
            </div>

            {loading ? (
                <div className="flex justify-center py-20">
                    <Loader2 className="h-8 w-8 animate-spin text-accent" />
                </div>
            ) : agents.length === 0 ? (
                <motion.div
                    initial={{ opacity: 0, scale: 0.98 }}
                    animate={{ opacity: 1, scale: 1 }}
                    transition={{ delay: 0.1, duration: 0.4 }}
                    className="glass-panel flex flex-col items-center justify-center p-16 text-center rounded-[2rem] border border-white/20 shadow-[var(--shadow-glass)] relative overflow-hidden"
                >
                    <div className="absolute inset-0 bg-gradient-to-b from-white/40 to-transparent dark:from-white/5 opacity-50 pointer-events-none" />
                    <div className="h-16 w-16 bg-accent/10 text-accent rounded-3xl flex items-center justify-center mb-6 ring-1 ring-accent/20">
                        <Sparkles className="h-8 w-8" />
                    </div>
                    <h3 className="text-lg font-semibold text-text mb-2">No workers installed</h3>
                    <p className="text-muted text-sm max-w-sm mb-8">
                        You haven't built any Claws yet. Head over to the chat builder and describe the problem you want to solve.
                    </p>
                    <Link href="/">
                        <Button variant="outline" className="rounded-2xl h-10 px-6 backdrop-blur-md bg-white/50 border-white/20 shadow-sm hover:bg-white/80 transition-all">
                            Go to builder
                        </Button>
                    </Link>
                </motion.div>
            ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                    <AnimatePresence>
                        {agents.map((agent, i) => (
                            <motion.div
                                key={agent.id}
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: i * 0.05 }}
                                className="glass-panel p-6 rounded-[2rem] flex flex-col hover:-translate-y-1 transition-all duration-300 border border-white/10 hover:border-accent/30 group cursor-pointer"
                                onClick={() => router.push(`/claws/${agent.id}`)}
                            >
                                <div className="flex justify-between items-start mb-4">
                                    <div className="h-12 w-12 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center text-accent">
                                        <Box className="h-6 w-6" />
                                    </div>
                                    <Badge variant={agent.status === "running" ? "accent" : "neutral"} className="capitalize">
                                        {agent.status}
                                    </Badge>
                                </div>
                                <h3 className="text-xl font-bold text-text mb-2 line-clamp-1">{agent.name}</h3>
                                <p className="text-sm text-muted line-clamp-2 mb-6 flex-1">
                                    {(agent.memory_profile as any)?.expected_outcomes?.[0] || "Custom AI worker generated by Planner."}
                                </p>
                                <div className="flex items-center gap-2 pt-4 border-t border-white/10">
                                    <Link href={`/claws/${agent.id}`} className="flex-1">
                                        <Button
                                            className="w-full bg-accent hover:bg-accent/90 text-white rounded-xl"
                                            onClick={(event) => event.stopPropagation()}
                                        >
                                            <PlayCircle className="w-4 h-4 mr-2" /> View Results
                                        </Button>
                                    </Link>
                                    <Link href={`/claws/${agent.id}/settings`}>
                                        <Button
                                            variant="outline"
                                            className="h-10 w-10 p-0 rounded-xl shrink-0 text-muted hover:text-text flex items-center justify-center"
                                            onClick={(event) => event.stopPropagation()}
                                        >
                                            <Settings className="w-4 h-4" />
                                        </Button>
                                    </Link>
                                </div>
                            </motion.div>
                        ))}
                    </AnimatePresence>
                </div>
            )}
        </div>
    );
}
