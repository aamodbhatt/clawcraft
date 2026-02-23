"use client";

import { useEffect, useMemo, useState } from "react";
import { CheckCheck, PencilLine, RefreshCcw, WandSparkles } from "lucide-react";

import { EmptyStateIllustration } from "@/components/illustrations";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SectionHeader } from "@/components/ui/section-header";
import { useToast } from "@/components/ui/toast-provider";
import { getAgents, getRuns, runAgentTask } from "@/lib/api";
import { Agent, TaskRun } from "@/lib/types";

type AssetType = "post" | "newsletter" | "short_script";

type Asset = {
  id: string;
  day: string;
  type: AssetType;
  title: string;
  body: string;
  approved: boolean;
};

function normalizeAssets(run?: TaskRun): Asset[] {
  const payload = run?.output_payload ?? {};
  const weeklyPlan = typeof payload.weekly_plan === "object" && payload.weekly_plan ? payload.weekly_plan as Record<string, unknown> : {};
  const days = Array.isArray(weeklyPlan.days) ? weeklyPlan.days as Array<Record<string, unknown>> : [];

  const result: Asset[] = [];
  days.forEach((day, index) => {
    const label = String(day.day ?? `Day ${index + 1}`);
    const assets = typeof day.assets === "object" && day.assets ? day.assets as Record<string, string> : {};

    result.push({
      id: `${index + 1}-post`,
      day: label,
      type: "post",
      title: `${label} Post`,
      body: String(assets.x_post ?? ""),
      approved: false,
    });
    result.push({
      id: `${index + 1}-newsletter`,
      day: label,
      type: "newsletter",
      title: `${label} Newsletter`,
      body: String(assets.newsletter ?? ""),
      approved: false,
    });
    result.push({
      id: `${index + 1}-short`,
      day: label,
      type: "short_script",
      title: `${label} Short Script`,
      body: String(assets.short_script ?? ""),
      approved: false,
    });
  });
  return result;
}

function typeLabel(type: AssetType) {
  if (type === "post") return "Post";
  if (type === "newsletter") return "Newsletter";
  return "Short script";
}

export function ResultsPage() {
  const { pushToast } = useToast();
  const [agent, setAgent] = useState<Agent | null>(null);
  const [runs, setRuns] = useState<TaskRun[]>([]);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [previewMode, setPreviewMode] = useState(false);
  const [busy, setBusy] = useState(false);

  const latestRun = runs[0];

  async function refresh() {
    const agents = await getAgents();
    setAgent(agents[0] ?? null);
    if (!agents[0]) {
      setRuns([]);
      setAssets([]);
      return;
    }
    const fetchedRuns = await getRuns(agents[0].id);
    setRuns(fetchedRuns);
    setAssets(normalizeAssets(fetchedRuns[0]));
  }

  useEffect(() => {
    refresh().catch((error) => {
      pushToast({ variant: "error", title: "Could not load results", description: error instanceof Error ? error.message : "Retry." });
    });
  }, []);

  const selectedAssets = useMemo(() => assets.filter((asset) => selected.includes(asset.id)), [assets, selected]);
  const approvedCount = useMemo(() => assets.filter((asset) => asset.approved).length, [assets]);

  function updateAsset(id: string, body: string) {
    setAssets((current) => current.map((asset) => (asset.id === id ? { ...asset, body } : asset)));
  }

  function approveAssets(ids: string[]) {
    const idSet = new Set(ids);
    setAssets((current) => current.map((asset) => (idSet.has(asset.id) ? { ...asset, approved: true } : asset)));
  }

  async function regenerateSelected() {
    if (!agent || selectedAssets.length === 0) {
      pushToast({ variant: "info", title: "Select at least one asset", description: "Choose cards first, then regenerate." });
      return;
    }
    setBusy(true);
    try {
      const first = selectedAssets[0];
      if (first.type === "post") {
        const postNumber = Number(first.id.split("-")[0]);
        const run = await runAgentTask(agent.id, "chat-command", {
          instruction: `Regenerate post ${postNumber} in a harsher tone`,
          demo_mode: agent.demo_mode,
        });
        const rewritten = typeof run.output_payload?.rewritten_post === "string" ? run.output_payload.rewritten_post : "";
        if (rewritten) {
          updateAsset(first.id, rewritten);
        }
      } else {
        await runAgentTask(agent.id, "chat-command", {
          instruction: "Give me 3 hooks for this newsletter",
          demo_mode: agent.demo_mode,
        });
      }
      pushToast({ variant: "success", title: "Regenerated", description: "Selected content has been refreshed." });
    } catch (error) {
      pushToast({ variant: "error", title: "Regeneration failed", description: error instanceof Error ? error.message : "Try again." });
    } finally {
      setBusy(false);
    }
  }

  function adjustTone() {
    if (selectedAssets.length === 0) {
      pushToast({ variant: "info", title: "Select assets first", description: "Then apply tone adjustments." });
      return;
    }
    setAssets((current) =>
      current.map((asset) =>
        selected.includes(asset.id)
          ? { ...asset, body: `${asset.body}\n\nTone note: keep this version sharper and more direct.` }
          : asset
      )
    );
    pushToast({ variant: "success", title: "Tone adjusted", description: "Selected assets were updated inline." });
  }

  if (!agent || assets.length === 0) {
    return (
      <Card className="grid gap-4 md:grid-cols-[1fr_auto] md:items-center">
        <div>
          <SectionHeader
            title="No results to review yet"
            description="Run your worker from Home to generate draft posts, newsletters, and scripts."
          />
        </div>
        <EmptyStateIllustration />
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      <Card>
        <SectionHeader
          title="Results and review"
          description="Edit inline, regenerate selectively, and approve the assets you want to schedule."
          action={
            <div className="flex items-center gap-2">
              {agent.demo_mode ? <Badge variant="warning">Demo data</Badge> : null}
              <Badge variant="neutral">{approvedCount}/{assets.length} approved</Badge>
            </div>
          }
        />
        <div className="flex flex-wrap gap-2">
          <Button variant="secondary" onClick={() => setPreviewMode((value) => !value)}>
            <PencilLine className="mr-2 h-4 w-4" />
            {previewMode ? "Edit mode" : "Preview mode"}
          </Button>
          <Button variant="outline" onClick={regenerateSelected} disabled={busy}>
            <RefreshCcw className="mr-2 h-4 w-4" />
            {busy ? "Regenerating..." : "Regenerate selected"}
          </Button>
          <Button variant="outline" onClick={adjustTone}>
            <WandSparkles className="mr-2 h-4 w-4" />
            Adjust tone
          </Button>
          <Button variant="primary" onClick={() => approveAssets(selected.length ? selected : assets.map((asset) => asset.id))}>
            <CheckCheck className="mr-2 h-4 w-4" />
            {selected.length ? "Approve selected" : "Approve all"}
          </Button>
        </div>
      </Card>

      <div className="grid gap-3 lg:grid-cols-2">
        {assets.map((asset) => {
          const checked = selected.includes(asset.id);
          return (
            <Card key={asset.id} className={checked ? "border-accent" : ""}>
              <div className="mb-2 flex items-start justify-between gap-2">
                <button
                  onClick={() =>
                    setSelected((current) =>
                      current.includes(asset.id) ? current.filter((id) => id !== asset.id) : [...current, asset.id]
                    )
                  }
                  className="text-left"
                >
                  <p className="text-sm font-semibold text-text">{asset.title}</p>
                  <p className="text-xs">{asset.day} · {typeLabel(asset.type)}</p>
                </button>
                <div className="flex gap-1">
                  <Badge variant="neutral">{typeLabel(asset.type)}</Badge>
                  {asset.approved ? <Badge variant="success">Approved</Badge> : <Badge variant="warning">Pending</Badge>}
                </div>
              </div>
              {previewMode ? (
                <div className="rounded-xl border border-border bg-panel-subtle p-3">
                  <p className="whitespace-pre-wrap text-sm text-text">{asset.body}</p>
                </div>
              ) : (
                <textarea
                  value={asset.body}
                  onChange={(event) => updateAsset(asset.id, event.target.value)}
                  className="min-h-36 w-full rounded-xl border border-border bg-panel-subtle p-3 text-sm text-text outline-none focus:border-accent focus:ring-2 focus:ring-ring/40"
                />
              )}
            </Card>
          );
        })}
      </div>

      {latestRun?.output_payload?.summary ? (
        <Card>
          <p className="text-xs uppercase tracking-[0.12em]">Latest run summary</p>
          <p className="mt-2">{String(latestRun.output_payload.summary)}</p>
        </Card>
      ) : null}
    </div>
  );
}
