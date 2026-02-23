from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import ScheduledPost


class SchedulerService:
    def replace_scheduled_posts(
        self,
        db: Session,
        agent_id: str,
        task_run_id: str,
        weekly_plan: dict,
    ) -> list[ScheduledPost]:
        # Keep previews deterministic for demo by replacing older scheduled items per agent.
        db.execute(delete(ScheduledPost).where(ScheduledPost.agent_id == agent_id))
        created: list[ScheduledPost] = []

        for day in weekly_plan.get("days", []):
            scheduled_for = datetime.fromisoformat(day["scheduled_for"])
            assets = day.get("assets", {})
            payloads = [
                ("x", "post", f"{day['day']} X Post", assets.get("x_post", "")),
                ("newsletter", "newsletter", f"{day['day']} Newsletter", assets.get("newsletter", "")),
                ("shorts", "video_script", f"{day['day']} Short Script", assets.get("short_script", "")),
            ]
            for platform, content_type, title, body in payloads:
                post = ScheduledPost(
                    agent_id=agent_id,
                    task_run_id=task_run_id,
                    platform=platform,
                    content_type=content_type,
                    title=title,
                    body=body,
                    scheduled_for=scheduled_for,
                    status="scheduled",
                    metadata_json={"day": day["day"], "trend": day.get("trend", "")},
                )
                db.add(post)
                created.append(post)

        db.commit()
        for item in created:
            db.refresh(item)
        return created

    @staticmethod
    def list_posts(db: Session, agent_id: str, limit: int = 50) -> list[ScheduledPost]:
        return list(
            db.scalars(
                select(ScheduledPost)
                .where(ScheduledPost.agent_id == agent_id)
                .order_by(ScheduledPost.scheduled_for.asc(), ScheduledPost.created_at.desc())
                .limit(limit)
            )
        )


scheduler_service = SchedulerService()
