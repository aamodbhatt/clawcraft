from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Optional

import httpx
import typer
import yaml
from rich.console import Console
from rich.table import Table

app = typer.Typer(help="Clawcraft control CLI")
console = Console()
ROOT = Path(__file__).resolve().parents[2]
API_URL = os.getenv("CC_API_URL", "http://localhost:8000")


def run(cmd: list[str], cwd: Path | None = None) -> int:
    process = subprocess.run(cmd, cwd=cwd or ROOT, check=False)
    return process.returncode


def require_command(cmd: str) -> None:
    if shutil.which(cmd) is None:
        console.print(f"Missing required command: {cmd}")
        raise typer.Exit(1)


@app.command()
def install() -> None:
    """Interactive local setup helper."""
    script = ROOT / "scripts" / "install.sh"
    if not script.exists():
        raise typer.Exit("Installer not found")
    raise_code = run(["bash", str(script)])
    raise typer.Exit(raise_code)


@app.command()
def start(detached: bool = typer.Option(True, help="Run services in detached mode")) -> None:
    """Start Clawcraft stack via Docker Compose."""
    require_command("docker")
    cmd = ["docker", "compose", "up"]
    if detached:
        cmd.append("-d")
    code = run(cmd, cwd=ROOT)
    raise typer.Exit(code)


@app.command()
def logs(service: Optional[str] = typer.Argument(None, help="Service name"), follow: bool = True) -> None:
    """Stream service logs."""
    require_command("docker")
    cmd = ["docker", "compose", "logs"]
    if follow:
        cmd.append("-f")
    if service:
        cmd.append(service)
    code = run(cmd, cwd=ROOT)
    raise typer.Exit(code)


@app.command()
def update() -> None:
    """Pull latest images and restart stack."""
    require_command("docker")
    script = ROOT / "scripts" / "update.sh"
    if script.exists():
        code = run(["bash", str(script)], cwd=ROOT)
        raise typer.Exit(code)
    run(["docker", "compose", "pull"], cwd=ROOT)
    code = run(["docker", "compose", "up", "-d", "--remove-orphans"], cwd=ROOT)
    raise typer.Exit(code)


@app.command()
def status() -> None:
    """Show platform and API status."""
    table = Table(title="Clawcraft Status")
    table.add_column("Check")
    table.add_column("Result")

    try:
        response = httpx.get(f"{API_URL}/healthz", timeout=3.0)
        response.raise_for_status()
        table.add_row("API", "healthy")
    except Exception as exc:  # pylint: disable=broad-except
        table.add_row("API", f"unreachable ({exc})")

    if shutil.which("docker") is None:
        table.add_row("Docker", "not installed")
    else:
        compose_ps = subprocess.run(
            ["docker", "compose", "ps", "--format", "json"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if compose_ps.returncode == 0 and compose_ps.stdout.strip():
            table.add_row("Docker", "running")
        else:
            table.add_row("Docker", "not running")

    console.print(table)


@app.command()
def plugins() -> None:
    """List locally installed claw plugins."""
    claw_dir = ROOT / "claws"
    table = Table(title="Installed Claws")
    table.add_column("Slug")
    table.add_column("Name")
    table.add_column("Version")

    for file in claw_dir.glob("*/claw.yaml"):
        data = yaml.safe_load(file.read_text(encoding="utf-8"))
        table.add_row(data.get("slug", "-"), data.get("name", "-"), data.get("version", "-"))

    console.print(table)


@app.command()
def permissions(
    agent_id: str = typer.Argument(..., help="Agent ID"),
    dry_run: Optional[bool] = typer.Option(None),
    approval_mode: Optional[bool] = typer.Option(None),
) -> None:
    """View or update agent safety controls."""
    if dry_run is None and approval_mode is None:
        response = httpx.get(
            f"{API_URL}/api/agents/{agent_id}",
            headers={"X-User-Id": "cli-user"},
            timeout=5.0,
        )
        response.raise_for_status()
        console.print(response.json())
        return

    payload: dict[str, bool] = {}
    if dry_run is not None:
        payload["dry_run"] = dry_run
    if approval_mode is not None:
        payload["approval_mode"] = approval_mode

    response = httpx.patch(
        f"{API_URL}/api/agents/{agent_id}/permissions",
        headers={"X-User-Id": "cli-user"},
        json=payload,
        timeout=5.0,
    )
    response.raise_for_status()
    console.print("Updated permissions")


if __name__ == "__main__":
    app()
