"use client";

import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { SectionHeader } from "@/components/ui/section-header";
import { useToast } from "@/components/ui/toast-provider";
import { getBrandVoice, updateBrandVoice } from "@/lib/api";

const PRESETS = [
  { id: "balanced", label: "Balanced" },
  { id: "bold", label: "Bold" },
  { id: "friendly", label: "Friendly" },
  { id: "analytical", label: "Analytical" },
] as const;

export function BrandVoiceEditor({ agentId }: { agentId: string | null }) {
  const { pushToast } = useToast();
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [preset, setPreset] = useState("balanced");
  const [tone, setTone] = useState(0.55);
  const [energy, setEnergy] = useState(0.6);
  const [formality, setFormality] = useState(0.45);
  const [humor, setHumor] = useState(0.25);
  const [phrases, setPhrases] = useState("Direct and useful");

  useEffect(() => {
    if (!agentId) return;
    setLoading(true);
    getBrandVoice(agentId)
      .then((profile) => {
        setPreset(profile.preset);
        setTone(profile.tone);
        setEnergy(profile.energy);
        setFormality(profile.formality);
        setHumor(profile.humor);
        setPhrases(profile.example_phrases.join(", "));
      })
      .catch((error) => {
        pushToast({ variant: "error", title: "Unable to load voice profile", description: error instanceof Error ? error.message : "Retry." });
      })
      .finally(() => setLoading(false));
  }, [agentId]);

  async function save() {
    if (!agentId) return;
    setSaving(true);
    try {
      await updateBrandVoice(agentId, {
        preset,
        tone,
        energy,
        formality,
        humor,
        example_phrases: phrases.split(",").map((item) => item.trim()).filter(Boolean),
      });
      pushToast({ variant: "success", title: "Brand voice updated", description: "Future drafts will use this profile." });
    } catch (error) {
      pushToast({ variant: "error", title: "Update failed", description: error instanceof Error ? error.message : "Retry." });
    } finally {
      setSaving(false);
    }
  }

  return (
    <Card>
      <SectionHeader
        title="Brand voice"
        description="Simple presets with fine tuning. Apply once, use everywhere."
        action={<Badge variant="accent">Primary setting</Badge>}
      />

      {loading ? (
        <div className="h-36 animate-pulse rounded-xl border border-border bg-panel-subtle" />
      ) : (
        <div className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {PRESETS.map((item) => (
              <Button key={item.id} size="sm" variant={preset === item.id ? "primary" : "secondary"} onClick={() => setPreset(item.id)}>
                {item.label}
              </Button>
            ))}
          </div>

          {[
            { label: "Tone", value: tone, set: setTone },
            { label: "Energy", value: energy, set: setEnergy },
            { label: "Formality", value: formality, set: setFormality },
            { label: "Humor", value: humor, set: setHumor },
          ].map((slider) => (
            <label key={slider.label} className="block">
              <div className="mb-1 flex items-center justify-between">
                <span className="text-sm text-text">{slider.label}</span>
                <span className="text-xs">{slider.value.toFixed(2)}</span>
              </div>
              <input
                className="h-2 w-full cursor-pointer appearance-none rounded-full bg-panel-subtle accent-[hsl(var(--accent))]"
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={slider.value}
                onChange={(event) => slider.set(Number(event.target.value))}
              />
            </label>
          ))}

          <div>
            <p className="mb-1 text-sm font-medium text-text">Example phrases</p>
            <Input value={phrases} onChange={(event) => setPhrases(event.target.value)} placeholder="Comma-separated phrases" />
            <p className="mt-1 text-xs">Example preview: "We found the trend, now ship one practical action before end of day."</p>
          </div>

          <Button onClick={save} disabled={!agentId || saving}>
            {saving ? "Saving..." : "Save brand voice"}
          </Button>
        </div>
      )}
    </Card>
  );
}
