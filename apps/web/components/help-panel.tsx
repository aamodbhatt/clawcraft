"use client";

import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { LifeBuoy, X } from "lucide-react";
import { useState } from "react";

import { Button } from "@/components/ui/button";

export function HelpPanel() {
  const [open, setOpen] = useState(false);

  return (
    <div className="fixed bottom-4 right-4 z-40">
      <AnimatePresence initial={false}>
        {open ? (
          <motion.div
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            className="mb-2 w-80 rounded-2xl border border-border bg-panel p-4 shadow-xl shadow-black/10 dark:shadow-black/30"
          >
            <div className="mb-3 flex items-center justify-between">
              <h3 className="text-sm font-semibold text-text">Quick Help</h3>
              <button onClick={() => setOpen(false)} className="rounded-md p-1 text-muted hover:bg-panel-subtle" aria-label="Close help panel">
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="space-y-3 text-xs">
              <div>
                <p className="font-medium text-text">What is a Claw?</p>
                <p>A Claw is a pre-configured AI worker focused on one business outcome.</p>
              </div>
              <div>
                <p className="font-medium text-text">How does this work?</p>
                <p>Start demo mode, run your week, review assets, then schedule and deliver.</p>
              </div>
              <div>
                <p className="font-medium text-text">What should I do next?</p>
                <p>Go to Home and click <span className="font-medium text-text">Generate my week</span>.</p>
              </div>
            </div>
            <div className="mt-3 border-t border-border pt-3">
              <Link href="/onboarding" className="text-xs font-medium text-accent hover:underline">
                Re-open onboarding guide
              </Link>
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
      <Button variant="secondary" size="sm" onClick={() => setOpen((v) => !v)} aria-label="Open help panel">
        <LifeBuoy className="mr-2 h-4 w-4" />
        Help
      </Button>
    </div>
  );
}
