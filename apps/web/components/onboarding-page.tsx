"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { CheckCircle2, ChevronRight, Sparkles } from "lucide-react";

import { OnboardingIllustration, SuccessIllustration } from "@/components/illustrations";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { SectionHeader } from "@/components/ui/section-header";
import { Switch } from "@/components/ui/switch";
import { useToast } from "@/components/ui/toast-provider";
import { connectIntegration, getPlugins, tryDemo, updateBrandVoice } from "@/lib/api";
import { Plugin } from "@/lib/types";

const steps = ["Choose worker", "Connect accounts", "Set voice", "Ready"];

const VOICE_PRESETS: Record<string, { tone: number; energy: number; formality: number; humor: number; phrase: string }> = {
  balanced: { tone: 0.56, energy: 0.58, formality: 0.45, humor: 0.25, phrase: "Direct and useful" },
  bold: { tone: 0.78, energy: 0.72, formality: 0.34, humor: 0.2, phrase: "Challenge assumptions, then offer a clear move" },
  friendly: { tone: 0.5, energy: 0.62, formality: 0.3, humor: 0.45, phrase: "Warm and practical with one clear takeaway" },
  analytical: { tone: 0.43, energy: 0.42, formality: 0.74, humor: 0.1, phrase: "Evidence first, concise recommendations second" },
};

export function OnboardingPage() {
  const { pushToast } = useToast();
  const [step, setStep] = useState(0);
  const [plugins, setPlugins] = useState<Plugin[]>([]);
  const [selectedClaw, setSelectedClaw] = useState("content-ops");
  const [demoMode, setDemoMode] = useState(true);
  const [niche, setNiche] = useState("creator economy");
  const [voicePreset, setVoicePreset] = useState<keyof typeof VOICE_PRESETS>("balanced");
  const [connectors, setConnectors] = useState({ slack: true, whatsapp: true, telegram: false, github: false });
  const [launching, setLaunching] = useState(false);
  const [createdAgent, setCreatedAgent] = useState<string>("");

  useEffect(() => {
    getPlugins().then(setPlugins).catch(() => setPlugins([]));
  }, []);

  const selectedPlugin = useMemo(() => plugins.find((p) => p.slug === selectedClaw), [plugins, selectedClaw]);

  const canContinue = step === 0 ? Boolean(selectedClaw) : step === 1 ? true : step === 2 ? Boolean(voicePreset) : true;

  async function launchWorker() {
    if (selectedClaw !== "content-ops") {
      pushToast({ variant: "info", title: "Coming soon", description: "SEO Ops and Founder Dev are shipping after Content Ops GA." });
      return;
    }

    setLaunching(true);
    try {
      const reportChannel = connectors.whatsapp ? "whatsapp" : "slack";
      const demo = await tryDemo(niche, reportChannel);
      const preset = VOICE_PRESETS[voicePreset];

      await updateBrandVoice(demo.agent.id, {
        preset: voicePreset,
        tone: preset.tone,
        energy: preset.energy,
        formality: preset.formality,
        humor: preset.humor,
        example_phrases: [preset.phrase],
      });

      const activeProviders = Object.entries(connectors)
        .filter(([, enabled]) => enabled)
        .map(([provider]) => provider);
      await Promise.all(activeProviders.map((provider) => connectIntegration(provider, ["read", "write"])));

      setCreatedAgent(demo.agent.id);
      setStep(3);
      pushToast({ variant: "success", title: "Your worker is ready", description: "You can generate your first week immediately." });
    } catch (error) {
      pushToast({
        variant: "error",
        title: "Setup failed",
        description: error instanceof Error ? error.message : "Please retry in demo mode.",
      });
    } finally {
      setLaunching(false);
    }
  }

  return (
    <div className="grid gap-5 lg:grid-cols-[1.1fr_1fr]">
      <Card className="overflow-hidden">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="accent">Guided setup</Badge>
          {demoMode ? <Badge variant="warning">Demo mode</Badge> : null}
        </div>
        <h1 className="mt-3 text-balance">Install your first AI worker</h1>
        <p className="mt-2 max-w-md">
          A Claw is a focused digital worker with predefined tools, memory, and guardrails for one business job.
        </p>
        <div className="mt-6">
          <OnboardingIllustration />
        </div>
      </Card>

      <Card>
        <SectionHeader
          title={steps[step]}
          description="You can finish this setup in under 60 seconds."
          tip="The fastest path is Content Ops in demo mode."
        />

        <div className="mb-5 grid grid-cols-4 gap-2">
          {steps.map((label, index) => (
            <div key={label} className="space-y-1">
              <div className={`h-1 rounded-full ${index <= step ? "bg-accent" : "bg-panel-subtle"}`} />
              <p className="text-[11px] text-muted">{label}</p>
            </div>
          ))}
        </div>

        {step === 0 ? (
          <div className="space-y-3">
            {[
              { slug: "content-ops", label: "Content Ops Claw", desc: "Generate, schedule, and deliver weekly content packs.", soon: false },
              { slug: "seo-ops", label: "SEO Ops Claw", desc: "Keyword strategy and publishing automation.", soon: true },
              { slug: "founder-dev", label: "Founder Dev Claw", desc: "Build and maintain product code with CI/CD.", soon: true },
            ].map((item) => (
              <button
                key={item.slug}
                onClick={() => !item.soon && setSelectedClaw(item.slug)}
                className={`w-full rounded-xl border p-3 text-left transition ${
                  selectedClaw === item.slug ? "border-accent bg-accent-soft" : "border-border bg-panel"
                } ${item.soon ? "cursor-not-allowed opacity-65" : "hover:border-accent/60"}`}
              >
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-text">{item.label}</p>
                  {item.soon ? <Badge variant="neutral">Coming soon</Badge> : <Badge variant="success">Available</Badge>}
                </div>
                <p className="mt-1 text-xs">{item.desc}</p>
              </button>
            ))}
            {selectedPlugin ? <p className="text-xs">Best fit: {selectedPlugin.market}</p> : null}
          </div>
        ) : null}

        {step === 1 ? (
          <div className="space-y-3">
            <label className="block text-xs font-medium uppercase tracking-[0.12em] text-muted">Niche</label>
            <Input value={niche} onChange={(event) => setNiche(event.target.value)} placeholder="creator economy" />
            <div className="space-y-2">
              {Object.entries(connectors).map(([provider, enabled]) => (
                <div key={provider} className="flex items-center justify-between rounded-xl border border-border bg-panel-subtle px-3 py-2.5">
                  <p className="text-sm capitalize text-text">{provider}</p>
                  <Switch
                    checked={enabled}
                    onCheckedChange={(checked) => setConnectors((current) => ({ ...current, [provider]: checked }))}
                  />
                </div>
              ))}
            </div>
            <div className="flex items-center justify-between rounded-xl border border-border bg-panel-subtle px-3 py-2.5">
              <div>
                <p className="text-sm text-text">Demo mode</p>
                <p className="text-xs">Runs the full flow without external API dependencies.</p>
              </div>
              <Switch checked={demoMode} onCheckedChange={setDemoMode} />
            </div>
          </div>
        ) : null}

        {step === 2 ? (
          <div className="space-y-3">
            <p className="text-sm">Choose how your worker should sound.</p>
            <div className="grid gap-2 sm:grid-cols-2">
              {(Object.keys(VOICE_PRESETS) as (keyof typeof VOICE_PRESETS)[]).map((preset) => (
                <button
                  key={preset}
                  onClick={() => setVoicePreset(preset)}
                  className={`rounded-xl border p-3 text-left capitalize ${
                    voicePreset === preset ? "border-accent bg-accent-soft" : "border-border bg-panel"
                  }`}
                >
                  <p className="text-sm font-medium text-text">{preset}</p>
                  <p className="mt-1 text-xs">{VOICE_PRESETS[preset].phrase}</p>
                </button>
              ))}
            </div>
            <div className="rounded-xl border border-border bg-panel-subtle p-3">
              <p className="text-xs font-medium uppercase tracking-[0.1em] text-muted">Example preview</p>
              <p className="mt-1 text-sm">
                “This week, focus on one trend and publish in three formats. Keep it practical and measurable.”
              </p>
            </div>
          </div>
        ) : null}

        {step === 3 ? (
          <div className="space-y-3">
            <SuccessIllustration />
            <p className="text-sm font-medium text-text">Your worker is ready.</p>
            <p>Agent id: <span className="font-mono text-xs text-text">{createdAgent.slice(0, 8)}</span></p>
            <div className="flex gap-2">
              <Link href="/" className="inline-flex">
                <Button>
                  Go to Home
                  <ChevronRight className="ml-2 h-4 w-4" />
                </Button>
              </Link>
              <Link href="/results" className="inline-flex">
                <Button variant="secondary">Review generated assets</Button>
              </Link>
            </div>
          </div>
        ) : null}

        {step < 3 ? (
          <div className="mt-6 flex items-center justify-between">
            <Button variant="ghost" onClick={() => setStep((current) => Math.max(0, current - 1))} disabled={step === 0}>
              Back
            </Button>
            {step < 2 ? (
              <Button onClick={() => setStep((current) => Math.min(current + 1, 2))} disabled={!canContinue}>
                Continue
                <ChevronRight className="ml-2 h-4 w-4" />
              </Button>
            ) : (
              <Button onClick={launchWorker} disabled={launching || !demoMode}>
                <Sparkles className="mr-2 h-4 w-4" />
                {launching ? "Preparing worker..." : "Your worker is ready"}
              </Button>
            )}
          </div>
        ) : null}
      </Card>
    </div>
  );
}
