import {
  ActivityEvent,
  Agent,
  BrandVoiceProfile,
  Plugin,
  ScheduledPost,
  TaskRun
} from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "";
const DEMO_USER = "demo-founder";

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-User-Id": DEMO_USER,
      ...(init?.headers || {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export async function getPlugins() {
  return request<Plugin[]>("/api/plugins");
}

export async function getAgents() {
  return request<Agent[]>("/api/agents");
}

export async function getAgent(agentId: string) {
  return request<Agent>(`/api/agents/${agentId}`);
}

export async function createAgent(body: Record<string, unknown>) {
  return request<Agent>("/api/agents", {
    method: "POST",
    body: JSON.stringify(body)
  });
}

export async function runAgentTask(agentId: string, taskType: string, payload: Record<string, unknown>) {
  return request<TaskRun>(`/api/agents/${agentId}/run?sync=true`, {
    method: "POST",
    body: JSON.stringify({ task_type: taskType, payload })
  });
}

export async function getRuns(agentId: string) {
  return request<TaskRun[]>(`/api/agents/${agentId}/runs`);
}

export async function getSchedules(agentId: string) {
  return request<any[]>(`/api/agents/${agentId}/schedules`);
}

export async function getScheduledPosts(agentId: string) {
  return request<ScheduledPost[]>(`/api/scheduled-posts/${agentId}`);
}

export async function getActivity(agentId: string) {
  return request<ActivityEvent[]>(`/api/activity/${agentId}`);
}

export async function getApprovals() {
  return request<any[]>("/api/approvals");
}

export async function resolveApproval(approvalId: string, approve: boolean) {
  return request(`/api/approvals/${approvalId}`, {
    method: "POST",
    body: JSON.stringify({ approve })
  });
}

export async function updatePermissions(agentId: string, body: Record<string, unknown>) {
  return request(`/api/agents/${agentId}/permissions`, {
    method: "PATCH",
    body: JSON.stringify(body)
  });
}

export async function killAgent(agentId: string) {
  return request<Agent>(`/api/agents/${agentId}/kill`, {
    method: "POST"
  });
}

export async function getBrandVoice(agentId: string) {
  return request<BrandVoiceProfile>(`/api/brand-voice/${agentId}`);
}

export async function updateBrandVoice(agentId: string, body: Record<string, unknown>) {
  return request<BrandVoiceProfile>(`/api/brand-voice/${agentId}`, {
    method: "PUT",
    body: JSON.stringify(body)
  });
}

export async function connectIntegration(provider: string, scopes: string[]) {
  return request("/api/integrations/connect", {
    method: "POST",
    body: JSON.stringify({ provider, scopes })
  });
}



export async function getPlans() {
  return request<any[]>("/api/billing/plans");
}

export async function getUsage() {
  return request<{ total_cost_usd: number; by_metric: { metric: string; cost_usd: number }[] }>("/api/billing/usage");
}

export async function getAuditLogs() {
  return request<any[]>("/api/audit/logs?limit=100");
}

export async function buildPlan(intent: string) {
  return request<{
    name: string;
    description: string;
    required_tools: string[];
    required_permissions: Record<string, boolean>;
    expected_outcomes: string[];
    recommended_schedule: string;
  }>("/api/agents/build-plan", {
    method: "POST",
    body: JSON.stringify({ intent })
  });
}

export async function compileClaw(plan: unknown) {
  return request<Agent>("/api/agents/compile-claw", {
    method: "POST",
    body: JSON.stringify({ plan })
  });
}

export async function tryDemo(niche: string, reportChannel: "slack" | "whatsapp" = "slack") {
  return request<{
    agent: { id: string; name: string; status: string; demo_mode: boolean };
    run: { id: string; task_type: string; status: string; summary: string };
  }>("/api/demo/try", {
    method: "POST",
    body: JSON.stringify({ niche, report_channel: reportChannel })
  });
}
