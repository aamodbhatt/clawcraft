from __future__ import annotations

import json
import re
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger("clawcraft.openrouter")


class OpenRouterClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def enabled(self) -> bool:
        return bool(self.settings.openrouter_api_key.strip())

    @property
    def model(self) -> str:
        return self.settings.openrouter_model

    def _chat(self, messages: list[dict[str, str]], *, max_tokens: int, temperature: float = 0.35) -> str | None:
        if not self.enabled:
            return None

        headers = {
            "Authorization": f"Bearer {self.settings.openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.settings.openrouter_http_referer,
            "X-Title": self.settings.openrouter_app_title,
        }
        payload = {
            "model": self.settings.openrouter_model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        try:
            with httpx.Client(timeout=self.settings.openrouter_timeout_seconds) as client:
                response = client.post(f"{self.settings.openrouter_base_url}/chat/completions", headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
            content = self._extract_content(data)
            if content:
                return content

            # Retry one fallback model if primary returns no content.
            payload["model"] = self.settings.openrouter_fallback_model
            with httpx.Client(timeout=self.settings.openrouter_timeout_seconds) as client:
                response = client.post(f"{self.settings.openrouter_base_url}/chat/completions", headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
            return self._extract_content(data)
        except Exception as exc:  # pylint: disable=broad-except
            logger.warning("openrouter.request_failed", model=self.settings.openrouter_model, error=str(exc))
            return None

    @staticmethod
    def _extract_content(data: dict[str, Any]) -> str | None:
        choices = data.get("choices", [])
        if not choices:
            return None
        message = choices[0].get("message", {})
        content = message.get("content")
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            text_parts: list[str] = []
            for part in content:
                if isinstance(part, dict) and part.get("type") == "text":
                    text_parts.append(str(part.get("text", "")))
            return "\n".join(text_parts).strip() if text_parts else None
        return None

    @staticmethod
    def _extract_json(text: str) -> dict[str, Any] | None:
        candidate = text.strip()
        if candidate.startswith("```"):
            candidate = re.sub(r"^```(?:json)?", "", candidate).strip()
            candidate = re.sub(r"```$", "", candidate).strip()

        if candidate.startswith("{") and candidate.endswith("}"):
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                pass

        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            return None
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return None

    def enhance_weekly_plan(
        self,
        *,
        weekly_plan: dict[str, Any],
        trends: list[dict[str, Any]],
        voice: dict[str, Any],
        niche: str,
    ) -> dict[str, Any] | None:
        days = weekly_plan.get("days", [])
        if not isinstance(days, list) or not days:
            return None

        prompt = (
            "You are a senior content strategist. Rewrite a weekly content plan in stronger quality while preserving "
            "the same structure and schedule. Return JSON only with this shape: "
            "{\"days\":[{\"day\":\"Monday\",\"x_post\":\"...\",\"newsletter\":\"...\",\"short_script\":\"...\"}, ...]}.\n"
            "Constraints: keep exactly 5 days, no markdown, concise and practical copy, brand-consistent tone.\n"
            f"Niche: {niche}\n"
            f"Voice: {json.dumps(voice)}\n"
            f"Top trends: {json.dumps(trends[:5])}\n"
            f"Current plan: {json.dumps(days)}"
        )
        text = self._chat(
            [
                {"role": "system", "content": "Return valid JSON only. Do not include code fences."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=2500,
            temperature=0.35,
        )
        if not text:
            return None

        parsed = self._extract_json(text)
        if not parsed:
            return None

        new_days = parsed.get("days")
        if not isinstance(new_days, list) or len(new_days) != len(days):
            return None

        merged_days: list[dict[str, Any]] = []
        for idx, day in enumerate(days):
            model_day = new_days[idx] if idx < len(new_days) else {}
            assets = day.get("assets", {})
            merged_days.append(
                {
                    **day,
                    "assets": {
                        "x_post": str(model_day.get("x_post", assets.get("x_post", ""))).strip() or assets.get("x_post", ""),
                        "newsletter": str(model_day.get("newsletter", assets.get("newsletter", ""))).strip() or assets.get("newsletter", ""),
                        "short_script": str(model_day.get("short_script", assets.get("short_script", ""))).strip()
                        or assets.get("short_script", ""),
                    },
                }
            )

        return {**weekly_plan, "days": merged_days}

    def rewrite_post(self, *, post_text: str, tone_hint: str, voice: dict[str, Any]) -> str | None:
        prompt = (
            "Rewrite this social post in one stronger version while preserving the core topic and CTA.\n"
            f"Tone request: {tone_hint}\n"
            f"Voice profile: {json.dumps(voice)}\n"
            "Return plain text only.\n"
            f"Post:\n{post_text}"
        )
        text = self._chat(
            [
                {"role": "system", "content": "You are a concise content editor. Return plain text only."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=420,
            temperature=0.5,
        )
        return text.strip() if text else None

    def newsletter_hooks(self, *, topic: str, voice: dict[str, Any], count: int = 3) -> list[str] | None:
        prompt = (
            f"Write {count} compelling newsletter hook lines for this topic: {topic}. "
            f"Voice profile: {json.dumps(voice)}. "
            "Return JSON only: {\"hooks\": [\"...\", \"...\", \"...\"]}"
        )
        text = self._chat(
            [
                {"role": "system", "content": "Return valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=260,
            temperature=0.55,
        )
        if not text:
            return None

        parsed = self._extract_json(text)
        if parsed and isinstance(parsed.get("hooks"), list):
            hooks = [str(item).strip() for item in parsed["hooks"] if str(item).strip()]
            return hooks[:count] if hooks else None

        lines = [line.strip("- ").strip() for line in text.splitlines() if line.strip()]
        return lines[:count] if lines else None


openrouter_client = OpenRouterClient()
