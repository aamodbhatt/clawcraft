"use client";

import { CircleHelp } from "lucide-react";

export function HelpTip({ text }: { text: string }) {
  return (
    <span className="group relative inline-flex items-center align-middle">
      <CircleHelp className="h-3.5 w-3.5 text-muted/80" />
      <span className="pointer-events-none absolute left-1/2 top-[125%] z-30 hidden w-52 -translate-x-1/2 rounded-lg border border-border bg-panel p-2 text-xs text-muted shadow-lg group-hover:block group-focus-within:block">
        {text}
      </span>
    </span>
  );
}
