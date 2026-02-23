from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.schemas.plugins import ClawConfig
from app.services.plugin_registry import plugin_registry

router = APIRouter(prefix="/api/plugins", tags=["plugins"])


class PluginActivateRequest(BaseModel):
    version: str


@router.get("", response_model=list[ClawConfig])
def list_plugins() -> list[ClawConfig]:
    return plugin_registry.list_plugins()


@router.get("/{slug}", response_model=ClawConfig)
def get_plugin(slug: str) -> ClawConfig:
    try:
        return plugin_registry.get_plugin(slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{slug}/versions")
def plugin_versions(slug: str) -> dict:
    plugin = get_plugin(slug)
    return {
        "slug": plugin.slug,
        "current_version": plugin.version,
        "available_versions": [plugin.version],
        "update_available": False,
    }


@router.post("/{slug}/activate")
def activate_plugin_version(slug: str, body: PluginActivateRequest) -> dict:
    plugin = get_plugin(slug)
    if body.version != plugin.version:
        raise HTTPException(
            status_code=409,
            detail="Requested version is not installed locally. Run `cc update` to install new plugin bundles.",
        )
    return {"slug": plugin.slug, "active_version": plugin.version, "status": "active"}
