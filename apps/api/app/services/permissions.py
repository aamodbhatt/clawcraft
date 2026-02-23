from dataclasses import dataclass


DESTRUCTIVE_ACTIONS = {
    "publish_content",
    "send_email",
    "filesystem_write",
    "terminal_exec",
    "deploy_release",
}

ACTION_TO_PERMISSION = {
    "browse_web": "browser",
    "filesystem_write": "filesystem",
    "send_email": "email",
    "terminal_exec": "terminal",
    "call_external_api": "apis",
    "publish_content": "apis",
    "deploy_release": "terminal",
}


@dataclass
class PermissionDecision:
    allowed: bool
    needs_approval: bool
    reason: str


class PermissionService:
    def check(
        self,
        action: str,
        permission_profile: dict,
        dry_run: bool,
        approval_mode: bool,
    ) -> PermissionDecision:
        permission_key = ACTION_TO_PERMISSION.get(action)
        if permission_key and not permission_profile.get(permission_key, False):
            return PermissionDecision(False, False, f"Permission '{permission_key}' is disabled")

        needs_approval = approval_mode and action in DESTRUCTIVE_ACTIONS
        if dry_run and action in DESTRUCTIVE_ACTIONS:
            return PermissionDecision(True, True, "Dry-run enabled; action simulated")

        return PermissionDecision(True, needs_approval, "Allowed")


permission_service = PermissionService()
