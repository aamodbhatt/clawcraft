"use client";

import { useEffect, useMemo, useState } from "react";
import { MessageSquareShare, Send, Timer } from "lucide-react";

import { EmptyStateIllustration } from "@/components/illustrations";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { SectionHeader } from "@/components/ui/section-header";
import { useToast } from "@/components/ui/toast-provider";
import { getAgents, getInbox, getScheduledPosts, sendDemoSummary } from "@/lib/api";
import { Agent, DemoInboxMessage, ScheduledPost } from "@/lib/types";

function groupByDay(posts: ScheduledPost[]) {
  const map = new Map<string, ScheduledPost[]>();
  posts.forEach((post) => {
    const day = new Date(post.scheduled_for).toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" });
    const current = map.get(day) ?? [];
    current.push(post);
    map.set(day, current);
  });
  return Array.from(map.entries());
}

export function SchedulePage() {
  const { pushToast } = useToast();
  const [agent, setAgent] = useState<Agent | null>(null);
  const [posts, setPosts] = useState<ScheduledPost[]>([]);
  const [inbox, setInbox] = useState<DemoInboxMessage[]>([]);
  const [sending, setSending] = useState<"" | "slack" | "whatsapp">("");

  async function refresh() {
    const agents = await getAgents();
    const selected = agents[0] ?? null;
    setAgent(selected);
    if (!selected) {
      setPosts([]);
      setInbox([]);
      return;
    }
    const [scheduled, inboxItems] = await Promise.all([getScheduledPosts(selected.id), getInbox(selected.id)]);
    setPosts(scheduled);
    setInbox(inboxItems);
  }

  useEffect(() => {
    refresh().catch((error) => {
      pushToast({ variant: "error", title: "Unable to load schedule", description: error instanceof Error ? error.message : "Retry." });
    });
  }, []);

  async function send(channel: "slack" | "whatsapp") {
    if (!agent) return;
    setSending(channel);
    try {
      await sendDemoSummary(agent.id, channel);
      pushToast({ variant: "success", title: `Sent to ${channel}`, description: "Demo inbox received the weekly summary." });
      await refresh();
    } catch (error) {
      pushToast({ variant: "error", title: "Delivery failed", description: error instanceof Error ? error.message : "Retry." });
    } finally {
      setSending("");
    }
  }

  const grouped = useMemo(() => groupByDay(posts), [posts]);

  if (!agent || posts.length === 0) {
    return (
      <Card className="grid gap-4 md:grid-cols-[1fr_auto] md:items-center">
        <div>
          <SectionHeader
            title="No scheduled content yet"
            description="Generate your week from Home. Scheduled drafts will appear here."
          />
        </div>
        <EmptyStateIllustration />
      </Card>
    );
  }

  return (
    <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
      <Card>
        <SectionHeader
          title="Schedule and delivery"
          description="Review queued posts and confirm demo delivery channels."
          action={agent.demo_mode ? <Badge variant="warning">Demo delivery</Badge> : null}
        />
        <div className="space-y-3">
          {grouped.map(([day, dayPosts]) => (
            <div key={day} className="rounded-xl border border-border bg-panel-subtle p-3">
              <div className="mb-2 flex items-center justify-between">
                <p className="text-sm font-medium text-text">{day}</p>
                <Badge variant="neutral">{dayPosts.length} items</Badge>
              </div>
              <div className="space-y-2">
                {dayPosts.map((post) => (
                  <div key={post.id} className="rounded-lg border border-border bg-panel px-3 py-2">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium text-text">{post.title}</p>
                      <div className="flex items-center gap-1">
                        <Badge variant="neutral">{post.platform}</Badge>
                        <Badge variant={post.status === "scheduled" ? "accent" : post.status === "pending" ? "warning" : "success"}>
                          {post.status}
                        </Badge>
                      </div>
                    </div>
                    <p className="mt-1 text-xs">{new Date(post.scheduled_for).toLocaleTimeString()}</p>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </Card>

      <Card>
        <SectionHeader title="Delivery queue" description="Send weekly updates to demo channels." />
        <div className="mb-4 flex gap-2">
          <Button variant="secondary" onClick={() => send("slack")} disabled={sending !== ""}>
            <Send className="mr-2 h-4 w-4" />
            {sending === "slack" ? "Sending..." : "Send to Slack (demo)"}
          </Button>
          <Button variant="outline" onClick={() => send("whatsapp")} disabled={sending !== ""}>
            <MessageSquareShare className="mr-2 h-4 w-4" />
            {sending === "whatsapp" ? "Sending..." : "Send to WhatsApp (demo)"}
          </Button>
        </div>
        <div className="space-y-2">
          {inbox.length === 0 ? (
            <div className="rounded-xl border border-border bg-panel-subtle p-3">
              <p>No delivery messages yet. Send one to validate your loop.</p>
            </div>
          ) : (
            inbox.slice(0, 6).map((item) => (
              <div key={item.id} className="rounded-xl border border-border bg-panel-subtle p-3">
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium text-text">{item.title}</p>
                  <Badge variant="neutral">{item.channel}</Badge>
                </div>
                <p className="mt-1 text-xs">{item.message}</p>
              </div>
            ))
          )}
        </div>
        <div className="mt-4 rounded-xl border border-border bg-panel-subtle p-3">
          <div className="flex items-center gap-2">
            <Timer className="h-4 w-4 text-accent" />
            <p className="text-xs">Status labels indicate queued, pending, and sent content states.</p>
          </div>
        </div>
      </Card>
    </div>
  );
}
