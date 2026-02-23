#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

check_command() {
  local cmd="$1"
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "[error] Missing dependency: $cmd"
    exit 1
  fi
}

printf "\nClawcraft Installer (safe local setup)\n"
printf "Repository: %s\n\n" "$ROOT_DIR"

check_command docker
check_command python3
check_command node

if ! docker compose version >/dev/null 2>&1; then
  echo "[error] Docker Compose v2 is required"
  exit 1
fi

if [ ! -f "$ROOT_DIR/.env" ]; then
  cp "$ROOT_DIR/.env.example" "$ROOT_DIR/.env"
  echo "[ok] Created .env from template"
fi

read -r -p "Set up demo integrations now (Slack/WhatsApp/GitHub stubs)? [y/N] " setup_integrations
if [[ "$setup_integrations" =~ ^[Yy]$ ]]; then
  mkdir -p "$ROOT_DIR/config"
  cat > "$ROOT_DIR/config/setup.env" <<'SETUP'
ENABLE_SLACK=true
ENABLE_WHATSAPP=true
ENABLE_GITHUB=true
SETUP
  echo "[ok] Wrote config/setup.env"
fi

echo "[info] Building and starting services..."
(
  cd "$ROOT_DIR"
  docker compose up -d --build
)

echo "[info] Running initial migrations"
"$ROOT_DIR/scripts/migrate.sh" || true

echo "\n[done] Clawcraft is starting"
echo "Web: http://localhost:3000"
echo "API: http://localhost:8000/healthz"
echo "Use 'cc status' after installing CLI for health checks."
