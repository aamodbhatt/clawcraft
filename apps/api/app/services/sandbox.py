from dataclasses import dataclass


@dataclass
class SandboxPolicy:
    network_enabled: bool
    filesystem_write: bool
    terminal_exec: bool
    max_runtime_seconds: int = 900


class SandboxService:
    def policy_from_permissions(self, permissions: dict) -> SandboxPolicy:
        return SandboxPolicy(
            network_enabled=permissions.get("browser", False) or permissions.get("apis", False),
            filesystem_write=permissions.get("filesystem", False),
            terminal_exec=permissions.get("terminal", False),
        )


sandbox_service = SandboxService()
