from typing import Any, Dict
from app.schemas.agents import AgentCreateRequest
from app.schemas.plugins import ClawPermissionProfile

class ClawCompiler:
    def compile(self, plan: Dict[str, Any]) -> AgentCreateRequest:
        """
        Translates an LLM-generated plan into a strict AgentCreateRequest.
        Enforces least privilege by default and maps intent to the nearest supported claw_slug.
        """
        # Right now we map all intents to the 'content-ops' base claw
        # In a generic system, this would map tools exactly, but "content-ops" 
        # is our primary capable demo claw. We configure its permissions dynamically based on the plan.
        
        raw_perms = plan.get("required_permissions", {})
        
        # Enforce safety limits (e.g., never allow terminal access through natural language unless verified)
        safe_perms = ClawPermissionProfile(
            browser=bool(raw_perms.get("browser", False)),
            filesystem=bool(raw_perms.get("filesystem", False)),
            email=bool(raw_perms.get("email", False)),
            apis=bool(raw_perms.get("apis", False)),
            terminal=False # Strictly denied for auto-generated claws
        )

        return AgentCreateRequest(
            claw_slug="content-ops",
            name=plan.get("name", "Custom Claw"),
            dry_run=True, # Safety default
            approval_mode=True, # Safety default
            demo_mode=False,
            permission_profile=safe_perms,
            memory_profile={"expected_outcomes": plan.get("expected_outcomes", [])},
            budget_cap_usd=20.0 # Small initial budget
        )

claw_compiler = ClawCompiler()
