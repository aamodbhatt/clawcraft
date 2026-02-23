#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[info] Pulling latest service images"
(
  cd "$ROOT_DIR"
  docker compose pull
)

echo "[info] Applying schema migrations"
"$ROOT_DIR/scripts/migrate.sh"

echo "[info] Restarting services"
(
  cd "$ROOT_DIR"
  docker compose up -d --remove-orphans
)

echo "[done] Update complete"
