import * as React from "react";

import { cn } from "@/lib/utils";

export function Card({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-border bg-panel p-5 shadow-[0_8px_28px_-16px_rgba(16,24,40,0.2)]",
        className
      )}
      {...props}
    />
  );
}
