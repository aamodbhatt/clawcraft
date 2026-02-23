export type Plugin = {
  slug: string;
  name: string;
  version: string;
  tagline: string;
  market: string;
  permission_profile: {
    browser: boolean;
    filesystem: boolean;
    email: boolean;
    terminal: boolean;
    apis: boolean;
  };
};

export type Agent = {
  id: string;
  claw_slug: string;
  name: string;
  status: string;
  dry_run: boolean;
  approval_mode: boolean;
  kill_switch: boolean;
  demo_mode: boolean;
  permission_profile: Record<string, boolean>;
  memory_profile: Record<string, unknown>;
  budget_cap_usd: number;
};

export type TaskRun = {
  id: string;
  task_type: string;
  status: string;
  started_at?: string;
  ended_at?: string;
  output_payload: Record<string, unknown>;
};

export type BrandVoiceProfile = {
  id: string;
  agent_id: string;
  preset: string;
  tone: number;
  energy: number;
  formality: number;
  humor: number;
  example_phrases: string[];
};

export type ScheduledPost = {
  id: string;
  task_run_id: string;
  platform: string;
  content_type: string;
  title: string;
  body: string;
  scheduled_for: string;
  status: string;
  metadata: Record<string, unknown>;
};

export type DemoInboxMessage = {
  id: string;
  channel: string;
  title: string;
  message: string;
  payload: Record<string, unknown>;
  created_at: string;
};

export type ActivityEvent = {
  topic: string;
  message: string;
  level: "info" | "error";
  created_at: string;
};
