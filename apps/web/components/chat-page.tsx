"use client";

import { FormEvent, useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { getAgents, runAgentTask } from "@/lib/api";
import { Agent } from "@/lib/types";

type ChatMessage = {
  role: "user" | "agent";
  text: string;
};

const QUICK_PROMPTS = [
  "Regenerate post 3 in a harsher tone",
  "Give me 3 hooks for this newsletter",
  "Rebuild this week's plan with a friendlier tone"
];

export function ChatPage() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [message, setMessage] = useState("");
  const [chat, setChat] = useState<ChatMessage[]>([
    { role: "agent", text: "Ask me to regenerate posts, create hooks, or rebuild your weekly plan." }
  ]);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    getAgents().then(setAgents).catch(() => setAgents([]));
  }, []);

  async function submit(prompt: string) {
    if (!prompt.trim()) {
      return;
    }
    setChat((current) => [...current, { role: "user", text: prompt }]);
    setMessage("");

    const agent = agents[0];
    if (!agent) {
      setChat((current) => [...current, { role: "agent", text: "No agent configured yet. Click Try the Demo on Dashboard first." }]);
      return;
    }

    setRunning(true);
    try {
      const run = await runAgentTask(agent.id, "chat-command", { instruction: prompt, demo_mode: agent.demo_mode });
      const payload = run.output_payload || {};
      const hooks = Array.isArray(payload.hooks) ? `\n\n- ${payload.hooks.join("\n- ")}` : "";
      const rewrite = typeof payload.rewritten_post === "string" ? `\n\n${payload.rewritten_post}` : "";
      const response = typeof payload.message === "string" ? payload.message : JSON.stringify(payload, null, 2);
      setChat((current) => [...current, { role: "agent", text: `${response}${hooks}${rewrite}`.trim() }]);
    } catch {
      setChat((current) => [...current, { role: "agent", text: "Execution failed. Check Dashboard activity and logs." }]);
    } finally {
      setRunning(false);
    }
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    await submit(message.trim());
  }

  return (
    <Card className="space-y-4">
      <div>
        <h2 className="text-xl font-semibold">Agent Chat</h2>
        <p className="text-sm text-zinc-500">Use natural language to revise specific assets instantly.</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {QUICK_PROMPTS.map((prompt) => (
          <Button key={prompt} variant="outline" size="sm" onClick={() => submit(prompt)}>
            {prompt}
          </Button>
        ))}
      </div>

      <div className="max-h-[58vh] space-y-3 overflow-y-auto rounded-xl border border-zinc-200 p-4 dark:border-zinc-800">
        {chat.map((item, idx) => (
          <div key={`${item.role}-${idx}`} className={`max-w-[85%] whitespace-pre-wrap rounded-xl px-3 py-2 text-sm ${item.role === "user" ? "ml-auto bg-sky-500 text-white" : "bg-zinc-100 text-zinc-900 dark:bg-zinc-900 dark:text-zinc-100"}`}>
            {item.text}
          </div>
        ))}
        {running ? <div className="max-w-[50%] rounded-xl bg-zinc-100 px-3 py-2 text-sm text-zinc-600 dark:bg-zinc-900 dark:text-zinc-300">Thinking...</div> : null}
      </div>

      <form onSubmit={onSubmit} className="flex gap-2">
        <Input value={message} onChange={(e) => setMessage(e.target.value)} placeholder="Ask your Claw to revise content..." />
        <Button type="submit" disabled={running}>Send</Button>
      </form>
    </Card>
  );
}
