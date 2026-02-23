from pathlib import Path

import yaml

from app.core.config import get_settings
from app.schemas.plugins import ClawConfig


class PluginRegistry:
    def __init__(self) -> None:
        self.settings = get_settings()

    def list_plugins(self) -> list[ClawConfig]:
        claw_dir = self.settings.claw_dir_path
        plugins: list[ClawConfig] = []
        if not claw_dir.exists():
            return plugins

        for file in claw_dir.glob("*/claw.yaml"):
            data = yaml.safe_load(file.read_text(encoding="utf-8"))
            data["system_prompt"] = self._load_prompt(file.parent, data.get("system_prompt", "system_prompt.md"))
            plugins.append(ClawConfig(**data))

        return sorted(plugins, key=lambda p: p.slug)

    def get_plugin(self, slug: str) -> ClawConfig:
        plugins = self.list_plugins()
        for plugin in plugins:
            if plugin.slug == slug:
                return plugin
        raise ValueError(f"Unknown claw plugin: {slug}")

    @staticmethod
    def _load_prompt(base_dir: Path, prompt_file: str) -> str:
        prompt_path = base_dir / prompt_file
        if not prompt_path.exists():
            return ""
        return prompt_path.read_text(encoding="utf-8")


plugin_registry = PluginRegistry()
