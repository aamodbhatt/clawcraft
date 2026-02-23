"use client";

import { useEffect, useMemo, useState } from "react";
import { CheckCircle2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Switch } from "@/components/ui/switch";
import { connectIntegration, createAgent, getPlugins } from "@/lib/api";
import { Plugin } from "@/lib/types";

const steps = ["Pick your outcome", "Connect channels", "Set your voice", "Launch safely"];

export function SetupWizard() {
  const [step, setStep] = useState(0);
  const [plugins, setPlugins] = useState<Plugin[]>([]);
  const [selectedPlugin, setSelectedPlugin] = useState<string>("content-ops");
  const [agentName, setAgentName] = useState("Content Ops Team Member");
  const [brandVoice, setBrandVoice] = useState("Direct, tactical, insight-heavy");
  const [demoMode, setDemoMode] = useState(true);
  const [integrations, setIntegrations] = useState<Record<string, boolean>>({
    slack: true,
    whatsapp: false,
    telegram: false,
    github: false
  });
  const [permissions, setPermissions] = useState({
    browser: true,
    filesystem: true,
    email: true,
    terminal: false,
    apis: true
  });
  const [dryRun, setDryRun] = useState(true);
  const [approvalMode, setApprovalMode] = useState(true);
  const [result, setResult] = useState<string>("");
  const [error, setError] = useState<string>("");

  useEffect(() => {
    getPlugins().then((data) => {
      setPlugins(data);
      if (data[0] && !data.find((plugin) => plugin.slug === selectedPlugin)) {
        setSelectedPlugin(data[0].slug);
      }
    });
  }, []);

  const selected = useMemo(
    () => plugins.find((plugin) => plugin.slug === selectedPlugin) || null,
    [plugins, selectedPlugin]
  );

  async function finishSetup() {
    try {
      const agent = await createAgent({
        claw_slug: selectedPlugin,
        name: agentName,
        dry_run: dryRun,
        approval_mode: approvalMode,
        demo_mode: demoMode,
        permission_profile: permissions,
        memory_profile: {
          brand_voice: brandVoice
        }
      });

      const enabledProviders = Object.entries(integrations)
        .filter(([, enabled]) => enabled)
        .map(([provider]) => provider);

      await Promise.all(
        enabledProviders.map((provider) => connectIntegration(provider, ["read", "write"]))
      );

      setResult(`Agent ${agent.name} created (${agent.id.slice(0, 8)})`);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Setup failed");
    }
  }

  return (
    <Card className="space-y-6">
      <div>
        <h2 className="text-xl font-semibold">Setup Wizard</h2>
        <p className="text-sm text-zinc-500">Get your first weekly content pack in under 3 minutes.</p>
      </div>

      <div className="grid gap-2 sm:grid-cols-4">
        {steps.map((title, idx) => (
          <div
            key={title}
            className={`rounded-lg border p-3 text-sm ${idx === step ? "border-sky-400 bg-sky-50 dark:bg-sky-950/30" : "border-zinc-200 dark:border-zinc-800"}`}
          >
            <p className="font-medium">{idx + 1}. {title}</p>
          </div>
        ))}
      </div>

      {error ? <div className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700 dark:border-rose-800 dark:bg-rose-950/40 dark:text-rose-300">{error}</div> : null}
      {result ? <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-sm text-emerald-700 dark:border-emerald-800 dark:bg-emerald-950/30 dark:text-emerald-300"><CheckCircle2 className="mr-1 inline-block h-4 w-4" /> {result}</div> : null}

      {step === 0 ? (
        <div className="space-y-3">
          <label className="text-sm font-medium">What job should this Claw own?</label>
          <div className="grid gap-3 sm:grid-cols-3">
            {plugins.map((plugin) => (
              <button
                key={plugin.slug}
                onClick={() => {
                  setSelectedPlugin(plugin.slug);
                  setPermissions(plugin.permission_profile);
                }}
                className={`rounded-xl border p-4 text-left ${plugin.slug === selectedPlugin ? "border-sky-400 bg-sky-50 dark:bg-sky-950/30" : "border-zinc-200 dark:border-zinc-800"}`}
              >
                <p className="font-semibold">{plugin.name}</p>
                <p className="mt-1 text-xs text-zinc-500">{plugin.tagline}</p>
              </button>
            ))}
          </div>
          <label className="text-sm font-medium">Name your digital employee</label>
          <Input value={agentName} onChange={(e) => setAgentName(e.target.value)} />
          {selected ? <p className="text-xs text-zinc-500">Best for: {selected.market}</p> : null}
        </div>
      ) : null}

      {step === 1 ? (
        <div className="space-y-3">
          <p className="text-sm text-zinc-500">Choose where updates should appear. You can start in demo mode, then connect real accounts later.</p>
          {Object.entries(integrations).map(([provider, enabled]) => (
            <div key={provider} className="flex items-center justify-between rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
              <span className="capitalize">{provider}</span>
              <Switch checked={enabled} onCheckedChange={(v) => setIntegrations((current) => ({ ...current, [provider]: v }))} />
            </div>
          ))}
        </div>
      ) : null}

      {step === 2 ? (
        <div className="space-y-3">
          <label className="text-sm font-medium">How should the content sound?</label>
          <Input value={brandVoice} onChange={(e) => setBrandVoice(e.target.value)} />
          <p className="text-xs text-zinc-500">Example: “Sharp, practical, no fluff. Use one contrarian hook.”</p>
        </div>
      ) : null}

      {step === 3 ? (
        <div className="space-y-3 text-sm">
          <div className="flex items-center justify-between rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
            <span>Dry-run mode</span>
            <Switch checked={dryRun} onCheckedChange={setDryRun} />
          </div>
          <div className="flex items-center justify-between rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
            <span>Approval mode</span>
            <Switch checked={approvalMode} onCheckedChange={setApprovalMode} />
          </div>
          <div className="flex items-center justify-between rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
            <span>Demo mode (recommended for first run)</span>
            <Switch checked={demoMode} onCheckedChange={setDemoMode} />
          </div>
          {Object.entries(permissions).map(([key, value]) => (
            <div key={key} className="flex items-center justify-between rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
              <span className="capitalize">{key}</span>
              <Switch checked={value} onCheckedChange={(v) => setPermissions((current) => ({ ...current, [key]: v }))} />
            </div>
          ))}
        </div>
      ) : null}

      <div className="flex items-center justify-between">
        <Button variant="outline" onClick={() => setStep((current) => Math.max(current - 1, 0))} disabled={step === 0}>Back</Button>
        {step < steps.length - 1 ? (
          <Button onClick={() => setStep((current) => Math.min(current + 1, steps.length - 1))}>Next</Button>
        ) : (
          <Button onClick={finishSetup}>Launch Content Ops Claw</Button>
        )}
      </div>
    </Card>
  );
}
