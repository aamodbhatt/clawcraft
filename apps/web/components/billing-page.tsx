"use client";

import { useEffect, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { getPlans, getUsage } from "@/lib/api";

export function BillingPage() {
  const [plans, setPlans] = useState<any[]>([]);
  const [usage, setUsage] = useState<{ total_cost_usd: number; by_metric: { metric: string; cost_usd: number }[] } | null>(null);

  useEffect(() => {
    Promise.all([getPlans(), getUsage()]).then(([planData, usageData]) => {
      setPlans(planData);
      setUsage(usageData);
    });
  }, []);

  return (
    <div className="grid gap-4 lg:grid-cols-3">
      {plans.map((plan) => (
        <Card key={plan.id} className="space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold">{plan.name}</h3>
            <Badge>{plan.id}</Badge>
          </div>
          <p className="text-3xl font-bold">${plan.monthly_price_usd}<span className="text-sm font-normal text-zinc-500">/mo</span></p>
          <p className="text-sm text-zinc-500">{plan.included_llm_credits} included LLM credits • {plan.seats} seats</p>
        </Card>
      ))}

      <Card className="lg:col-span-3">
        <h3 className="text-lg font-semibold">Usage Summary</h3>
        <p className="text-sm text-zinc-500">Total usage cost: ${usage?.total_cost_usd?.toFixed(2) || "0.00"}</p>
        <div className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {(usage?.by_metric || []).map((metric) => (
            <div key={metric.metric} className="rounded-lg border border-zinc-200 p-3 dark:border-zinc-800">
              <p className="text-sm font-medium">{metric.metric}</p>
              <p className="text-lg font-semibold">${metric.cost_usd.toFixed(2)}</p>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
