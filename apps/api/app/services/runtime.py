from __future__ import annotations

from datetime import datetime, timezone
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models import AgentInstance, TaskRun
from app.schemas.plugins import ClawConfig
from app.services.activity import activity_broker
from app.services.brand_voice_service import brand_voice_service
from app.services.content_ops_pipeline import content_ops_pipeline
from app.services.demo_inbox_service import demo_inbox_service
from app.services.openrouter_client import openrouter_client
from app.services.permissions import permission_service
from app.services.scheduler_service import scheduler_service
from app.services.human_summary import human_summary as human_summary_generator

logger = get_logger("clawcraft.runtime")

class ClawbotRuntimeService:
    def run_task(self, db: Session, agent: AgentInstance, task: TaskRun, plugin: ClawConfig) -> None:
        task.status = "running"
        task.started_at = datetime.now(timezone.utc)
        db.commit()

        activity_broker.publish(agent.id, "run.started", f"Started {task.task_type} for {agent.name}")
        logger.info(
            "run.started",
            agent_id=agent.id,
            run_id=task.id,
            task_type=task.task_type,
            claw_slug=agent.claw_slug,
            demo_mode=agent.demo_mode,
        )

        try:
            if agent.claw_slug == "content-ops":
                output = self._run_content_ops(db, agent, task)
            elif agent.claw_slug == "seo-ops":
                output = self._run_seo_ops_stub(task)
            else:
                output = self._run_founder_dev_stub(task)

            task.output_payload = output
            task.status = "completed"
            task.ended_at = datetime.now(timezone.utc)
            db.commit()
            activity_broker.publish(agent.id, "run.completed", f"Completed {task.task_type}", output)
            logger.info(
                "run.completed",
                agent_id=agent.id,
                run_id=task.id,
                task_type=task.task_type,
                summary=output.get("summary", ""),
            )
        except Exception as exc:  # pylint: disable=broad-except
            task.status = "failed"
            task.ended_at = datetime.now(timezone.utc)
            task.error = str(exc)
            db.commit()
            activity_broker.publish(agent.id, "run.failed", f"Run failed: {exc}", level="error")
            logger.error(
                "run.failed",
                agent_id=agent.id,
                run_id=task.id,
                task_type=task.task_type,
                error=str(exc),
            )

    def _run_content_ops(self, db: Session, agent: AgentInstance, task: TaskRun) -> dict:
        payload = task.input_payload or {}
        task_type = task.task_type.lower()

        voice_profile = brand_voice_service.get_or_create(db, agent)
        voice = {
            "preset": voice_profile.preset,
            "tone": voice_profile.tone,
            "energy": voice_profile.energy,
            "formality": voice_profile.formality,
            "humor": voice_profile.humor,
            "example_phrases": voice_profile.example_phrases,
        }

        if task_type == "chat-command":
            instruction = str(payload.get("instruction", ""))
            return self._run_content_chat_command(db, agent, instruction, voice)

        niche = str(payload.get("niche", "creator economy"))
        demo_mode = bool(payload.get("demo_mode", agent.demo_mode))
        report_channel = str(payload.get("report_channel", "slack"))
        send_summary = bool(payload.get("send_summary", True))

        steps: list[str] = []

        activity_broker.publish(agent.id, "content.scraping", "Scraping curated RSS and demo social sources")
        steps.append("Scraped curated RSS feeds and demo X/Reddit/YouTube sources")
        signals = content_ops_pipeline.collect_signals(demo_mode=demo_mode, niche=niche)

        activity_broker.publish(agent.id, "content.trends", "Detecting and scoring trends")
        trends = content_ops_pipeline.rank_trends(signals)
        steps.append(f"Scored {len(signals)} signals and ranked {len(trends)} trends")

        activity_broker.publish(agent.id, "content.drafting", "Drafting posts, newsletter, and short scripts")
        weekly_plan = content_ops_pipeline.generate_weekly_plan(
            trends,
            voice,
            niche=niche,
            allow_llm=not demo_mode,
        )
        steps.append("Generated a 5-day content plan with reusable templates")

        llm_enhanced = bool(weekly_plan.pop("llm_enhanced", False))
        if llm_enhanced:
            activity_broker.publish(agent.id, "content.llm", f"Enhanced drafts with {openrouter_client.model}")
            steps.append(f"Enhanced copy with {openrouter_client.model}")

        publish_decision = permission_service.check(
            action="publish_content",
            permission_profile=agent.permission_profile,
            dry_run=agent.dry_run,
            approval_mode=agent.approval_mode,
        )
        if publish_decision.needs_approval:
            task.requires_approval = True
            task.approval_status = "pending"

        activity_broker.publish(agent.id, "content.scheduling", "Scheduling content for the week")
        scheduled_posts = scheduler_service.replace_scheduled_posts(
            db,
            agent_id=agent.id,
            task_run_id=task.id,
            weekly_plan=weekly_plan,
        )
        steps.append(f"Queued {len(scheduled_posts)} scheduled posts")

        summary_message = (
            f"Weekly Content Pack is ready. Top trends: {', '.join(item['topic'] for item in trends[:3]) or niche}. "
            f"{len(scheduled_posts)} assets scheduled."
        )
        inbox_item = None
        if send_summary:
            activity_broker.publish(agent.id, "content.delivery", f"Sending weekly summary to {report_channel.title()} (demo)")
            inbox_item = demo_inbox_service.add_message(
                db,
                user_id=agent.user_id,
                agent_id=agent.id,
                channel=report_channel,
                title="Weekly Content Pack (Demo)",
                message=summary_message,
                payload={"trends": trends[:3], "scheduled_count": len(scheduled_posts)},
            )
            steps.append(f"Sent weekly summary to demo {report_channel} inbox")

        human_summary = human_summary_generator.summarize_run(
            raw_logs=steps,
            expected_outcomes=["A weekly content plan with scheduled drafts based on live trends"]
        )
        activity_broker.publish(agent.id, "content.summary", human_summary)

        return {
            "mode": "demo" if demo_mode else "live",
            "niche": niche,
            "summary": human_summary,
            "what_just_happened": steps,
            "trend_signals": sorted(signals, key=lambda item: item["score"], reverse=True)[:12],
            "trends": trends,
            "brand_voice": voice,
            "weekly_plan": weekly_plan,
            "scheduled_posts_preview": [
                {
                    "id": post.id,
                    "platform": post.platform,
                    "content_type": post.content_type,
                    "title": post.title,
                    "scheduled_for": post.scheduled_for.isoformat(),
                    "status": post.status,
                }
                for post in scheduled_posts[:10]
            ],
            "weekly_summary_message": summary_message,
            "delivery": {
                "report_channel": report_channel,
                "inbox_message_id": inbox_item.id if inbox_item else None,
                "approval_required": publish_decision.needs_approval,
                "dry_run": agent.dry_run,
            },
            "llm": {
                "enabled": openrouter_client.enabled,
                "model": openrouter_client.model if openrouter_client.enabled else None,
                "drafts_enhanced": llm_enhanced,
            },
            "templates": {
                "x_post": "Hook + insight + CTA",
                "newsletter": "Subject + 3 tactical tests",
                "short_script": "Hook + body + CTA",
            },
            "stub_notes": [
                "Slack/WhatsApp delivery is simulated for demo mode.",
                "External publishing remains simulated unless integrations are connected.",
            ],
        }

    def _run_content_chat_command(
        self,
        db: Session,
        agent: AgentInstance,
        instruction: str,
        voice: dict,
    ) -> dict:
        lowered = instruction.lower()
        latest_content_run = db.scalar(
            select(TaskRun)
            .where(
                TaskRun.agent_id == agent.id,
                TaskRun.status == "completed",
                TaskRun.task_type.in_(["content-cycle", "generate-week", "content-cycle-demo"]),
            )
            .order_by(
                TaskRun.ended_at.desc().nullslast(),
                TaskRun.started_at.desc().nullslast(),
                TaskRun.id.desc(),
            )
        )

        trends = []
        weekly_days = []
        if latest_content_run and isinstance(latest_content_run.output_payload, dict):
            trends = latest_content_run.output_payload.get("trends", [])
            weekly_days = latest_content_run.output_payload.get("weekly_plan", {}).get("days", [])

        if not instruction.strip():
            return {"message": "Tell me what to change. Example: 'Regenerate post 3 in a harsher tone'."}

        regenerate_match = re.search(r"regenerate\s+post\s+(\d+)", lowered)
        if regenerate_match and weekly_days:
            idx = max(1, int(regenerate_match.group(1))) - 1
            day = weekly_days[idx % len(weekly_days)]
            tone_hint = "harsher" if "harsher" in lowered or "harder" in lowered else "sharper"
            base_post = day["assets"]["x_post"]
            updated = (
                f"{base_post}\n\n{tone_hint.title()} rewrite: "
                f"If you ignore this {day['trend']} angle this week, you are donating attention to competitors."
            )
            if openrouter_client.enabled:
                llm_updated = openrouter_client.rewrite_post(
                    post_text=base_post,
                    tone_hint=tone_hint,
                    voice=voice,
                )
                if llm_updated:
                    updated = llm_updated
            message = f"Regenerated post {idx + 1} in a {tone_hint} tone."
            return {"message": message, "post_index": idx + 1, "rewritten_post": updated}

        if "hook" in lowered and "newsletter" in lowered:
            topic = trends[0]["topic"] if trends else "Creator Workflow"
            hooks = openrouter_client.newsletter_hooks(topic=topic, voice=voice, count=3) if openrouter_client.enabled else None
            if not hooks:
                hooks = [
                    f"{topic} is the lever creators are underusing this week.",
                    f"Most creators miss this {topic} pattern until it's too late.",
                    f"Steal this {topic} playbook before your niche catches up.",
                ]
            return {
                "message": "Here are 3 hooks for your newsletter.",
                "hooks": hooks,
                "voice": voice,
            }

        fallback = (
            "I can regenerate specific posts, generate hooks, and rebuild your weekly plan. "
            "Try: 'Regenerate post 3 in a harsher tone'."
        )
        return {"message": fallback, "voice": voice}

    @staticmethod
    def _run_seo_ops_stub(task: TaskRun) -> dict:
        return {
            "status": "stub",
            "message": "SEO Ops plugin scaffolding is live. Connect GSC + CMS to enable full execution.",
            "requested_task": task.task_type,
        }

    @staticmethod
    def _run_founder_dev_stub(task: TaskRun) -> dict:
        return {
            "status": "stub",
            "message": "Founder Dev plugin scaffolding is live. Connect GitHub + deployment provider to execute.",
            "requested_task": task.task_type,
        }


runtime_service = ClawbotRuntimeService()
