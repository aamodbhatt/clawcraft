from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from app.services.source_adapters import fetch_rss_signals

CURATED_RSS_FEEDS = [
    {"name": "Hacker News", "url": "https://news.ycombinator.com/rss"},
    {"name": "TechCrunch", "url": "https://techcrunch.com/feed/"},
    {"name": "The Verge", "url": "https://www.theverge.com/rss/index.xml"},
    {"name": "Wired", "url": "https://www.wired.com/feed/rss"},
]

SOURCE_WEIGHTS = {
    "rss": 1.0,
    "x": 1.35,
    "reddit": 1.2,
    "youtube": 1.3,
}

STOP_WORDS = {
    "with",
    "from",
    "that",
    "this",
    "into",
    "your",
    "have",
    "about",
    "using",
    "every",
    "week",
    "their",
    "they",
    "will",
}

class ContentOpsPipeline:
    @staticmethod
    def _demo_payload() -> dict[str, Any]:
        data_path = Path(__file__).resolve().parents[1] / "data" / "content_ops_demo_sources.json"
        if not data_path.exists():
            return {}
        try:
            return json.loads(data_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}

    def _demo_signals(self) -> list[dict[str, Any]]:
        payload = self._demo_payload()
        signals: list[dict[str, Any]] = []

        for post in payload.get("x_posts", []):
            signals.append(
                {
                    "source": "x",
                    "source_name": "X",
                    "title": str(post.get("text", "")),
                    "url": str(post.get("url", "")),
                    "engagement": float(post.get("likes", 0)),
                }
            )
        for post in payload.get("reddit_posts", []):
            signals.append(
                {
                    "source": "reddit",
                    "source_name": f"r/{post.get('subreddit', 'demo')}",
                    "title": str(post.get("title", "")),
                    "url": str(post.get("url", "")),
                    "engagement": float(post.get("upvotes", 0)),
                }
            )
        for transcript in payload.get("youtube_transcripts", []):
            title = str(transcript.get("title", "")).strip()
            snippet = str(transcript.get("snippet", "")).strip()
            joined = f"{title} {snippet}".strip()
            signals.append(
                {
                    "source": "youtube",
                    "source_name": str(transcript.get("channel", "YouTube")),
                    "title": joined,
                    "url": str(transcript.get("url", "")),
                    "engagement": float(transcript.get("views", 0)),
                }
            )
        return signals

    def collect_signals(self, demo_mode: bool, niche: str) -> list[dict[str, Any]]:
        signals: list[dict[str, Any]] = []
        for feed in CURATED_RSS_FEEDS:
            entries = fetch_rss_signals(feed["url"], limit=3)
            for entry in entries:
                signals.append(
                    {
                        "source": "rss",
                        "source_name": feed["name"],
                        "title": entry.get("title", ""),
                        "url": feed["url"],
                        "engagement": float(entry.get("score", 1)),
                    }
                )

        if demo_mode:
            signals.extend(self._demo_signals())
        else:
            from app.services.source_adapters import fetch_reddit_signals

            reddit_entries = fetch_reddit_signals(niche.replace(" ", ""), limit=5)
            for entry in reddit_entries:
                signals.append(
                    {
                        "source": "reddit",
                        "source_name": f"r/{niche.replace(' ', '')}",
                        "title": entry.get("title", ""),
                        "url": entry.get("url", ""),
                        "engagement": float(entry.get("score", 1)),
                    }
                )

        if not any(item.get("title") for item in signals):
            signals.extend(self._demo_signals())

        return [self._normalize_signal(item) for item in signals if item.get("title")]

    @staticmethod
    def _normalize_signal(signal: dict[str, Any]) -> dict[str, Any]:
        title = re.sub(r"\s+", " ", signal.get("title", "")).strip()
        source = signal.get("source", "rss")
        engagement = float(signal.get("engagement", 0))
        quality = min(1.0, math.log10(engagement + 10) / 2.2)
        base = SOURCE_WEIGHTS.get(source, 1.0)
        score = round((0.42 + quality) * base * 100, 2)
        tokens = [
            token
            for token in re.findall(r"[A-Za-z]{4,}", title.lower())
            if token not in STOP_WORDS
        ]
        return {
            "source": source,
            "source_name": signal.get("source_name", source),
            "title": title,
            "url": signal.get("url", ""),
            "engagement": engagement,
            "score": score,
            "tokens": tokens,
        }

    def rank_trends(self, normalized_signals: list[dict[str, Any]], top_n: int = 6) -> list[dict[str, Any]]:
        token_scores: defaultdict[str, float] = defaultdict(float)
        token_sources: defaultdict[str, set[str]] = defaultdict(set)
        token_examples: defaultdict[str, list[str]] = defaultdict(list)

        for signal in normalized_signals:
            seen = set()
            for token in signal["tokens"]:
                if token in seen:
                    continue
                token_scores[token] += signal["score"]
                token_sources[token].add(signal["source"])
                if len(token_examples[token]) < 3:
                    token_examples[token].append(signal["title"])
                seen.add(token)

        ranked = sorted(token_scores.items(), key=lambda item: (-item[1], item[0]))[:top_n]
        trends: list[dict[str, Any]] = []
        for token, score in ranked:
            source_count = len(token_sources[token])
            confidence = round(min(0.95, 0.45 + source_count * 0.13 + score / 1000), 2)
            trends.append(
                {
                    "topic": token.replace("ai", "AI") if token == "ai" else token.title(),
                    "score": round(score, 2),
                    "confidence": confidence,
                    "sources": sorted(token_sources[token]),
                    "examples": token_examples[token],
                }
            )

        return trends

    @staticmethod
    def _voice_style(voice: dict[str, Any]) -> str:
        preset = voice.get("preset", "balanced")
        tone = float(voice.get("tone", 0.55))
        energy = float(voice.get("energy", 0.6))
        formality = float(voice.get("formality", 0.45))

        style = [preset]
        style.append("assertive" if tone > 0.7 else "calm" if tone < 0.4 else "direct")
        style.append("high-energy" if energy > 0.65 else "steady")
        style.append("formal" if formality > 0.65 else "conversational")
        return ", ".join(style)

    def generate_weekly_plan(
        self,
        trends: list[dict[str, Any]],
        voice: dict[str, Any],
        niche: str = "creator economy",
        allow_llm: bool = True,
    ) -> dict[str, Any]:
        from app.services.openrouter_client import openrouter_client

        if not trends:
            trends = [
                {"topic": "Audience Research"},
                {"topic": "Workflow Automation"},
                {"topic": "Content Repurposing"},
            ]

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        style = self._voice_style(voice)
        phrases = voice.get("example_phrases", [])
        phrase = phrases[0] if phrases else "Ship the simplest next move"

        slots: list[dict[str, Any]] = []
        start = datetime.now(timezone.utc).replace(hour=15, minute=0, second=0, microsecond=0)

        for idx, day in enumerate(days):
            trend = trends[idx % len(trends)]
            topic = trend.get("topic", niche).strip()
            hook = f"{topic} is where creators can gain unfair leverage this week."
            newsletter_subject = f"{topic}: 3 moves worth testing this week"
            tone_hint = "crisp and assertive" if float(voice.get("tone", 0.55)) >= 0.7 else "clear and practical"
            slots.append(
                {
                    "day": day,
                    "trend": topic,
                    "scheduled_for": (start + timedelta(days=idx)).isoformat(),
                    "rationale": f"{day} focuses on {topic} using a {style} voice.",
                    "assets": {
                        "x_post": (
                            f"{hook}\n\n"
                            f"Most teams overcomplicate execution. Start with one repeatable system and ship today.\n\n"
                            f"{phrase} #CreatorEconomy"
                        ),
                        "newsletter": (
                            f"Subject: {newsletter_subject}\n\n"
                            f"Opening: {hook}\n"
                            "1) What changed this week\n"
                            "2) One experiment to run\n"
                            "3) One asset to repurpose today\n\n"
                            f"Voice: {tone_hint}."
                        ),
                        "short_script": (
                            f"Hook: Here is the fastest way to use {topic} this week.\n"
                            "Body: Show one practical workflow and one common mistake.\n"
                            f"CTA: {phrase}."
                        ),
                    },
                }
            )

        base_plan = {
            "style": style,
            "voice_phrase": phrase,
            "days": slots,
            "llm_enhanced": False,
        }

        if not allow_llm or not openrouter_client.enabled:
            return base_plan

        enhanced = openrouter_client.enhance_weekly_plan(
            weekly_plan=base_plan,
            trends=trends,
            voice=voice,
            niche=niche,
        )
        if not enhanced:
            return base_plan

        enhanced["llm_enhanced"] = True
        return enhanced

    @staticmethod
    def human_summary(weekly_plan: dict[str, Any], trends: list[dict[str, Any]]) -> str:
        top = ", ".join(item["topic"] for item in trends[:3]) if trends else "creator workflows"
        return (
            f"Scanned sources, ranked trends ({top}), drafted a 5-day content plan, "
            "queued scheduled posts, and prepared the weekly summary message."
        )


content_ops_pipeline = ContentOpsPipeline()
