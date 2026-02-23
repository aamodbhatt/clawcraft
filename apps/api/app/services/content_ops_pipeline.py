from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from app.services.source_adapters import fetch_rss_signals

CURATED_RSS_FEEDS = [
    {"name": "Hacker News", "url": "https://news.ycombinator.com/rss"},
    {"name": "TechCrunch", "url": "https://techcrunch.com/feed/"},
    {"name": "HubSpot Marketing", "url": "https://blog.hubspot.com/marketing/rss.xml"},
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

TEMPLATE_LIBRARY = {
    "x_post": "{hook} {insight} {cta}",
    "newsletter": "Subject: {subject}\n\n{opening}\n\n3 things to test this week:\n1) {bullet1}\n2) {bullet2}\n3) {bullet3}\n\n{close}",
    "short_script": "Hook: {hook}\nBody: {body}\nCTA: {cta}",
}


class ContentOpsPipeline:
    def __init__(self) -> None:
        self._demo_data = self._load_demo_sources()

    @staticmethod
    def _load_demo_sources() -> dict[str, Any]:
        path = Path(__file__).resolve().parents[1] / "data" / "content_ops_demo_sources.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def collect_signals(self, demo_mode: bool, niche: str) -> list[dict[str, Any]]:
        signals: list[dict[str, Any]] = []
        for feed in CURATED_RSS_FEEDS:
            entries = fetch_rss_signals(feed["url"], limit=5)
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

        signals.extend(self._static_social_signals())

        if demo_mode:
            signals.append(
                {
                    "source": "x",
                    "source_name": "@clawcraft_demo",
                    "title": f"{niche.title()} creators are asking for faster weekly planning workflows",
                    "url": "https://x.com/clawcraft_demo/status/demo",
                    "engagement": 550.0,
                }
            )

        return [self._normalize_signal(item) for item in signals if item.get("title")]

    def _static_social_signals(self) -> list[dict[str, Any]]:
        signals: list[dict[str, Any]] = []
        for item in self._demo_data.get("x_posts", []):
            signals.append(
                {
                    "source": "x",
                    "source_name": item.get("author", "x"),
                    "title": item.get("text", ""),
                    "url": item.get("url", ""),
                    "engagement": float(item.get("likes", 0)),
                }
            )
        for item in self._demo_data.get("reddit_posts", []):
            signals.append(
                {
                    "source": "reddit",
                    "source_name": item.get("subreddit", "reddit"),
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "engagement": float(item.get("upvotes", 0)),
                }
            )
        for item in self._demo_data.get("youtube_transcripts", []):
            signals.append(
                {
                    "source": "youtube",
                    "source_name": item.get("channel", "youtube"),
                    "title": f"{item.get('title', '')}: {item.get('snippet', '')}",
                    "url": item.get("url", ""),
                    "engagement": float(item.get("views", 0)),
                }
            )
        return signals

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

    def generate_weekly_plan(self, trends: list[dict[str, Any]], voice: dict[str, Any]) -> dict[str, Any]:
        if not trends:
            trends = [
                {
                    "topic": "Creator Workflows",
                    "score": 100,
                    "confidence": 0.5,
                    "sources": ["demo"],
                    "examples": ["Creators are asking for fast weekly systems"],
                }
            ]

        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
        style = self._voice_style(voice)
        phrases = voice.get("example_phrases", [])
        phrase = phrases[0] if phrases else "Ship the simplest next move"

        slots: list[dict[str, Any]] = []
        start = datetime.utcnow().replace(hour=15, minute=0, second=0, microsecond=0)
        for idx, day in enumerate(days):
            trend = trends[idx % len(trends)]
            hook = f"{trend['topic']} is the signal to act on this week."
            insight = f"Top confidence {trend['confidence']} from {', '.join(trend['sources'])}."
            cta = "Reply with your current workflow and I will tailor the next post."

            x_post = TEMPLATE_LIBRARY["x_post"].format(hook=hook, insight=insight, cta=cta)
            newsletter = TEMPLATE_LIBRARY["newsletter"].format(
                subject=f"{trend['topic']}: The playbook for this week",
                opening=f"In a {style} voice, we turn one trend into reusable content assets.",
                bullet1=f"Break down {trend['topic']} into one tactical thread",
                bullet2="Convert the thread into a one-page newsletter",
                bullet3="Turn the newsletter into a 45-second short script",
                close=phrase,
            )
            short_script = TEMPLATE_LIBRARY["short_script"].format(
                hook=f"Stop guessing. {trend['topic']} is already moving.",
                body=f"Today we show one repeatable move creators can ship in 30 minutes.",
                cta="Comment 'plan' and I will send the full checklist.",
            )

            slots.append(
                {
                    "day": day,
                    "trend": trend["topic"],
                    "scheduled_for": (start + timedelta(days=idx)).isoformat(),
                    "assets": {
                        "x_post": x_post,
                        "newsletter": newsletter,
                        "short_script": short_script,
                    },
                }
            )

        return {
            "style": style,
            "voice_phrase": phrase,
            "days": slots,
            "templates_used": list(TEMPLATE_LIBRARY.keys()),
        }

    @staticmethod
    def human_summary(weekly_plan: dict[str, Any], trends: list[dict[str, Any]]) -> str:
        top = ", ".join(item["topic"] for item in trends[:3]) if trends else "creator workflows"
        return (
            f"Scanned sources, ranked trends ({top}), drafted a 5-day content plan, "
            "queued scheduled posts, and prepared the weekly summary message."
        )


content_ops_pipeline = ContentOpsPipeline()
