"use client";

import { useEffect, useState } from "react";
import { RefreshCw, ShieldCheck } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SectionHeader } from "@/components/ui/section-header";
import { useToast } from "@/components/ui/toast-provider";
import { getAgents, getAuditLogs, getRuns } from "@/lib/api";
import { Agent, TaskRun } from "@/lib/types";

export function LogsPage() {
  const { pushToast } = useToast();
  const [agent, setAgent] = useState<Agent | null>(null);
  const [latestRun, setLatestRun] = useState<TaskRun | null>(null);
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  async function refresh() {
    setLoading(true);
    try {
      const agents = await getAgents();
      setAgent(agents[0] ?? null);
      if (agents[0]) {
        const runs = await getRuns(agents[0].id);
        setLatestRun(runs[0] ?? null);
      } else {
        setLatestRun(null);
      }
      const fetchedLogs = await getAuditLogs();
      setLogs(fetchedLogs);
    } catch (error) {
      pushToast({ variant: "error", title: "Could not load logs", description: error instanceof Error ? error.message : "Retry." });
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  const summary =
    (typeof latestRun?.output_payload?.summary === "string" && latestRun.output_payload.summary) ||
    "No run summary yet. Generate your week from Home first.";

  const justDid =
    Array.isArray(latestRun?.output_payload?.what_just_happened) ? latestRun.output_payload.what_just_happened as string[] : [];

  return (
    <div className="space-y-4">
      <Card>
        <SectionHeader
          title="Logs and trust"
          description="Inspect what your worker did before publishing outcomes."
          action={
            <Button variant="secondary" size="sm" onClick={refresh} disabled={loading}>
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
          }
        />
        <div className="rounded-xl border border-border bg-panel-subtle p-3">
          <p className="text-xs uppercase tracking-[0.1em]">What the agent just did</p>
          <p className="mt-2 text-sm text-text">{summary}</p>
          {justDid.length > 0 ? (
            <ul className="mt-2 space-y-1">
              {justDid.map((line, index) => (
                <li key={index} className="text-xs text-muted">• {line}</li>
              ))}
            </ul>
          ) : null}
        </div>
      </Card>

      <div className="grid gap-4 lg:grid-cols-[1fr_0.9fr]">
        <Card>
          <SectionHeader title="Terminal stream" description="Low-level audit lines for precise debugging." />
          <div className="terminal h-[24rem] overflow-y-auto rounded-xl border border-border p-3 text-xs leading-6">
            {logs.length === 0 ? (
              <p>[boot] Waiting for audit events...</p>
            ) : (
              logs.map((log) => (
                <p key={log.id}>
                  [{new Date(log.created_at).toISOString()}] {log.actor} {log.action} {log.resource_type}:{log.resource_id}
                </p>
              ))
            )}
          </div>
        </Card>

        <Card>
          <SectionHeader
            title="Audit timeline"
            description="Human-readable action history."
            action={agent?.demo_mode ? <Badge variant="warning">Demo data</Badge> : null}
          />
          <div className="max-h-[24rem] space-y-2 overflow-y-auto pr-1">
            {logs.length === 0 ? (
              <p>No audit events yet.</p>
            ) : (
              logs.slice(0, 30).map((log) => (
                <div key={log.id} className="rounded-xl border border-border bg-panel-subtle p-3">
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-text">{log.action}</p>
                    <ShieldCheck className="h-4 w-4 text-accent" />
                  </div>
                  <p className="text-xs">{log.resource_type}:{log.resource_id}</p>
                  <p className="mt-1 text-xs">{new Date(log.created_at).toLocaleString()}</p>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}
