"use client";

import { useEffect, useState } from "react";
import { AlertTriangle, Shield } from "lucide-react";

import { BrandVoiceEditor } from "@/components/brand-voice-editor";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SectionHeader } from "@/components/ui/section-header";
import { Switch } from "@/components/ui/switch";
import { useToast } from "@/components/ui/toast-provider";
import { getAgents, killAgent, updatePermissions } from "@/lib/api";
import { Agent } from "@/lib/types";

export function SettingsPage() {
  const { pushToast } = useToast();
  const [agent, setAgent] = useState<Agent | null>(null);
  const [loading, setLoading] = useState(true);

  async function refresh() {
    setLoading(true);
    try {
      const agents = await getAgents();
      setAgent(agents[0] ?? null);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refresh().catch((error) => {
      pushToast({ variant: "error", title: "Unable to load settings", description: error instanceof Error ? error.message : "Retry." });
    });
  }, []);

  async function patch(body: Record<string, unknown>, successMessage: string) {
    if (!agent) return;
    try {
      await updatePermissions(agent.id, body);
      pushToast({ variant: "success", title: successMessage });
      await refresh();
    } catch (error) {
      pushToast({ variant: "error", title: "Update failed", description: error instanceof Error ? error.message : "Retry." });
    }
  }

  async function triggerKillSwitch() {
    if (!agent) return;
    try {
      await killAgent(agent.id);
      pushToast({ variant: "success", title: "Kill switch enabled", description: "The worker has been paused." });
      await refresh();
    } catch (error) {
      pushToast({ variant: "error", title: "Kill switch failed", description: error instanceof Error ? error.message : "Retry." });
    }
  }

  if (!agent && !loading) {
    return (
      <Card>
        <SectionHeader
          title="Settings are unavailable"
          description="Install a worker in onboarding before changing brand voice or safety settings."
        />
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      <Card>
        <SectionHeader
          title="Agent settings"
          description="Brand voice and safety controls. Keep defaults unless you need tighter guardrails."
          action={agent?.demo_mode ? <Badge variant="warning">Demo mode enabled</Badge> : null}
        />
        <div className="grid gap-3 md:grid-cols-3">
          <div className="rounded-xl border border-border bg-panel-subtle p-3">
            <p className="text-xs uppercase tracking-[0.1em]">Status</p>
            <p className="mt-1 text-sm font-medium text-text">{agent?.status ?? "Not installed"}</p>
          </div>
          <div className="rounded-xl border border-border bg-panel-subtle p-3">
            <p className="text-xs uppercase tracking-[0.1em]">Budget cap</p>
            <p className="mt-1 text-sm font-medium text-text">${agent?.budget_cap_usd ?? 0}</p>
          </div>
          <div className="rounded-xl border border-border bg-panel-subtle p-3">
            <p className="text-xs uppercase tracking-[0.1em]">Claw</p>
            <p className="mt-1 text-sm font-medium text-text">{agent?.claw_slug ?? "-"}</p>
          </div>
        </div>
      </Card>

      <div className="grid gap-4 lg:grid-cols-2">
        <BrandVoiceEditor agentId={agent?.id ?? null} />

        <Card>
          <SectionHeader title="Safety controls" description="These apply to every run." />
          {agent ? (
            <div className="space-y-3">
              <div className="flex items-center justify-between rounded-xl border border-border bg-panel-subtle px-3 py-2.5">
                <div>
                  <p className="text-sm text-text">Dry-run mode</p>
                  <p className="text-xs">Simulate sensitive actions before execution.</p>
                </div>
                <Switch checked={agent.dry_run} onCheckedChange={(value) => patch({ dry_run: value }, `Dry-run ${value ? "enabled" : "disabled"}`)} />
              </div>
              <div className="flex items-center justify-between rounded-xl border border-border bg-panel-subtle px-3 py-2.5">
                <div>
                  <p className="text-sm text-text">Approval mode</p>
                  <p className="text-xs">Require explicit approval for sensitive actions.</p>
                </div>
                <Switch
                  checked={agent.approval_mode}
                  onCheckedChange={(value) => patch({ approval_mode: value }, `Approval mode ${value ? "enabled" : "disabled"}`)}
                />
              </div>
              <div className="flex items-center justify-between rounded-xl border border-border bg-panel-subtle px-3 py-2.5">
                <div>
                  <p className="text-sm text-text">Demo mode</p>
                  <p className="text-xs">Use deterministic demo sources and simulated delivery.</p>
                </div>
                <Switch checked={agent.demo_mode} onCheckedChange={(value) => patch({ demo_mode: value }, `Demo mode ${value ? "enabled" : "disabled"}`)} />
              </div>

              <details className="rounded-xl border border-border bg-panel-subtle p-3">
                <summary className="cursor-pointer text-sm font-medium text-text">Advanced permissions</summary>
                <div className="mt-3 space-y-2">
                  {Object.entries(agent.permission_profile).map(([key, value]) => (
                    <div key={key} className="flex items-center justify-between rounded-lg border border-border bg-panel px-3 py-2">
                      <p className="text-sm capitalize text-text">{key}</p>
                      <Switch
                        checked={Boolean(value)}
                        onCheckedChange={(checked) =>
                          patch({ permission_profile: { ...agent.permission_profile, [key]: checked } }, `${key} permission updated`)
                        }
                      />
                    </div>
                  ))}
                </div>
              </details>
            </div>
          ) : null}
        </Card>
      </div>

      <Card className="border-danger/50">
        <SectionHeader
          title="Emergency control"
          description="Pause all new runs immediately."
          action={<Badge variant="danger">Critical</Badge>}
        />
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-danger/40 bg-rose-50/50 p-3 dark:bg-rose-950/20">
          <div className="flex items-center gap-2">
            <Shield className="h-4 w-4 text-danger" />
            <p className="text-sm text-text">Kill switch is {agent?.kill_switch ? "enabled" : "disabled"}.</p>
          </div>
          <Button variant="danger" onClick={triggerKillSwitch} disabled={!agent || agent.kill_switch}>
            <AlertTriangle className="mr-2 h-4 w-4" />
            {agent?.kill_switch ? "Paused" : "Enable kill switch"}
          </Button>
        </div>
      </Card>
    </div>
  );
}
