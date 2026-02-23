import re
from typing import Any, Dict, List

from pydantic import BaseModel, Field

from app.services.openrouter_client import openrouter_client


class ProposedClaw(BaseModel):
    name: str = Field(description="A short, catchy human-readable name for the AI worker.")
    description: str = Field(description="A 1-2 sentence description of what the worker will do.")
    required_tools: List[str] = Field(description="A list of tool slugs needed (e.g. 'jira', 'github', 'notion'). Leave empty if unknown.")
    required_permissions: Dict[str, bool] = Field(description="A dictionary mapping 'browser', 'filesystem', 'email', 'terminal', 'apis' to true/false.")
    expected_outcomes: List[str] = Field(description="3 bullet points of tangible things the user will receive.")
    recommended_schedule: str = Field(description="Human readable schedule recommendation, e.g. 'Runs daily at 9am'.")

class LLMPlanner:
    @staticmethod
    def _normalize_plan(parsed: Dict[str, Any], user_intent: str) -> Dict[str, Any]:
        required_permissions = parsed.get("required_permissions", {})
        normalized_perms = {
            "browser": bool(required_permissions.get("browser", False)),
            "filesystem": bool(required_permissions.get("filesystem", False)),
            "email": bool(required_permissions.get("email", False)),
            "terminal": False,
            "apis": bool(required_permissions.get("apis", False)),
        }

        outcomes = parsed.get("expected_outcomes")
        if not isinstance(outcomes, list) or not outcomes:
            outcomes = [
                "A focused weekly execution plan with clear deliverables",
                "Draft outputs ready for review and approval",
                "A short summary of completed actions and next steps",
            ]

        tools = parsed.get("required_tools")
        if not isinstance(tools, list):
            tools = []

        name = str(parsed.get("name", "")).strip() or "Custom Claw"
        description = str(parsed.get("description", "")).strip() or f"Autonomous worker for: {user_intent}"
        schedule = str(parsed.get("recommended_schedule", "")).strip() or "weekly on Monday at 09:00 local time"

        return {
            "name": name[:96],
            "description": description[:320],
            "required_tools": [str(tool).strip() for tool in tools if str(tool).strip()][:8],
            "required_permissions": normalized_perms,
            "expected_outcomes": [str(item).strip() for item in outcomes if str(item).strip()][:4],
            "recommended_schedule": schedule[:120],
        }

    @staticmethod
    def _fallback_plan(user_intent: str) -> Dict[str, Any]:
        lowered = user_intent.lower()
        compact = re.sub(r"[^a-zA-Z0-9 ]+", " ", user_intent).strip()
        words = [word for word in compact.split() if word]
        short_name = " ".join(words[:4]).title() or "Custom Worker"

        permissions = {
            "browser": any(token in lowered for token in ["trend", "research", "scrape", "search", "reddit", "youtube", "rss", "web"]),
            "filesystem": any(token in lowered for token in ["save", "report", "document", "export", "summary"]),
            "email": any(token in lowered for token in ["email", "newsletter", "outreach"]),
            "terminal": False,
            "apis": any(token in lowered for token in ["post", "publish", "slack", "whatsapp", "x", "linkedin", "wordpress", "webflow"]),
        }

        tools: List[str] = []
        if permissions["browser"]:
            tools.extend(["web_search", "rss_feed_reader"])
        if permissions["apis"]:
            tools.append("api_connector")
        if permissions["filesystem"]:
            tools.append("document_generator")
        if not tools:
            tools = ["task_planner"]

        schedule = "weekly on Monday at 09:00 local time"
        if "daily" in lowered:
            schedule = "daily at 09:00 local time"
        elif "hourly" in lowered:
            schedule = "hourly during work hours"

        return {
            "name": f"{short_name} Claw",
            "description": f"Autonomous worker focused on: {user_intent}",
            "required_tools": tools,
            "required_permissions": permissions,
            "expected_outcomes": [
                "A prioritized execution plan based on your goal",
                "Draft deliverables ready for review before publishing",
                "A concise run summary you can share with your team",
            ],
            "recommended_schedule": schedule,
        }

    async def create_plan(self, user_intent: str) -> Dict[str, Any]:
        """Translates natural language user intent into a structured Claw definition."""
        prompt = (
            "You are an expert product architect at Clawcraft. A user wants to build an autonomous AI worker (a 'Claw'). "
            "Interpret their intent and propose a structured definition for this worker. "
            "The worker should be focused, solve a specific problem, and use the least privileges necessary.\n\n"
            f"User Intent: '{user_intent}'\n\n"
            "Return ONLY valid JSON matching this schema:\n"
            "{\n"
            "  \"name\": \"...\",\n"
            "  \"description\": \"...\",\n"
            "  \"required_tools\": [\"tool1\", \"tool2\"],\n"
            "  \"required_permissions\": {\"browser\": false, \"filesystem\": false, \"email\": false, \"terminal\": false, \"apis\": false},\n"
            "  \"expected_outcomes\": [\"...\", \"...\", \"...\"],\n"
            "  \"recommended_schedule\": \"...\"\n"
            "}"
        )

        response_text = openrouter_client._chat(
            messages=[
                {"role": "system", "content": "You are a JSON-only API that strictly outputs the requested schema."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=600,
            temperature=0.4,
        )
        if not response_text:
            return self._fallback_plan(user_intent)

        parsed = openrouter_client._extract_json(response_text)
        if not parsed:
            return self._fallback_plan(user_intent)

        return self._normalize_plan(parsed, user_intent)

planner_service = LLMPlanner()
