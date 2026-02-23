"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { Compass, House, Sparkles, CalendarClock, Settings2, ScrollText } from "lucide-react";

import { HelpPanel } from "@/components/help-panel";
import { ThemeToggle } from "@/components/theme-toggle";
import { cn } from "@/lib/utils";

const nav = [
  { href: "/onboarding", label: "Onboarding", icon: Compass },
  { href: "/", label: "Home", icon: House },
  { href: "/results", label: "Results", icon: Sparkles },
  { href: "/schedule", label: "Schedule", icon: CalendarClock },
  { href: "/settings", label: "Settings", icon: Settings2 },
  { href: "/logs", label: "Logs", icon: ScrollText },
];

const nextAction: Record<string, string> = {
  "/onboarding": "Install your first Content Ops worker in demo mode.",
  "/": "Run Generate my week to produce your next content pack.",
  "/results": "Review drafts, edit inline, then approve the best assets.",
  "/schedule": "Confirm queue timing and send the demo summary.",
  "/settings": "Tune voice and safety defaults only if needed.",
  "/logs": "Verify what the agent did before sharing outcomes.",
};

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const currentAction = nextAction[pathname] ?? "Use Home to run your worker.";

  return (
    <div className="min-h-screen bg-bg pb-10">
      <header className="sticky top-0 z-20 border-b border-border/90 bg-bg/88 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <div>
            <p className="text-[11px] font-medium uppercase tracking-[0.22em] text-muted">Clawcraft</p>
            <h1 className="text-lg font-semibold text-text">Installable AI Workers</h1>
          </div>
          <ThemeToggle />
        </div>
        <div className="mx-auto max-w-6xl px-4 pb-3">
          <nav className="flex items-center gap-1 overflow-x-auto rounded-xl border border-border bg-panel p-1">
            {nav.map((item) => {
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "relative flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                    active ? "text-text" : "text-muted hover:text-text"
                  )}
                >
                  {active ? (
                    <motion.span
                      layoutId="active-nav"
                      className="absolute inset-0 rounded-lg border border-border bg-panel-subtle"
                      transition={{ type: "spring", stiffness: 380, damping: 32 }}
                    />
                  ) : null}
                  <item.icon className="relative h-4 w-4" />
                  <span className="relative whitespace-nowrap">{item.label}</span>
                </Link>
              );
            })}
          </nav>
          <p className="mt-2 text-xs text-muted">
            Next step: <span className="font-medium text-text">{currentAction}</span>
          </p>
        </div>
      </header>

      <main className="mx-auto mt-6 w-full max-w-6xl px-4">{children}</main>
      <HelpPanel />
    </div>
  );
}
