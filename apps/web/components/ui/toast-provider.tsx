"use client";

import { AnimatePresence, motion } from "framer-motion";
import { CheckCircle2, AlertCircle, Info } from "lucide-react";
import { createContext, useContext, useMemo, useState } from "react";

type ToastVariant = "success" | "error" | "info";

type ToastInput = {
  title: string;
  description?: string;
  variant?: ToastVariant;
};

type ToastItem = ToastInput & {
  id: string;
  variant: ToastVariant;
};

const ToastContext = createContext<{ pushToast: (toast: ToastInput) => void } | null>(null);

function toastIcon(variant: ToastVariant) {
  if (variant === "success") return <CheckCircle2 className="h-4 w-4 text-success" />;
  if (variant === "error") return <AlertCircle className="h-4 w-4 text-danger" />;
  return <Info className="h-4 w-4 text-accent" />;
}

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([]);

  const api = useMemo(
    () => ({
      pushToast(toast: ToastInput) {
        const item: ToastItem = {
          id: crypto.randomUUID(),
          variant: toast.variant ?? "info",
          title: toast.title,
          description: toast.description,
        };
        setToasts((current) => [...current, item].slice(-4));
        window.setTimeout(() => {
          setToasts((current) => current.filter((entry) => entry.id !== item.id));
        }, 3600);
      },
    }),
    []
  );

  return (
    <ToastContext.Provider value={api}>
      {children}
      <div className="pointer-events-none fixed right-4 top-4 z-[100] w-[min(22rem,calc(100vw-2rem))] space-y-2">
        <AnimatePresence initial={false}>
          {toasts.map((toast) => (
            <motion.div
              key={toast.id}
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              className="pointer-events-auto rounded-xl border border-border bg-panel p-3 shadow-lg shadow-black/5 dark:shadow-black/30"
            >
              <div className="flex items-start gap-2">
                <div className="mt-0.5">{toastIcon(toast.variant)}</div>
                <div>
                  <p className="text-sm font-medium text-text">{toast.title}</p>
                  {toast.description ? <p className="mt-1 text-xs text-muted">{toast.description}</p> : null}
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error("useToast must be used within ToastProvider");
  }
  return context;
}
