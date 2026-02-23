#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "[info] Running lightweight schema migration (create missing tables)..."
if command -v docker >/dev/null 2>&1; then
  (
    cd "$ROOT_DIR"
    if docker compose ps api >/dev/null 2>&1; then
      docker compose exec -T api python -c "from app.core.database import Base, engine; Base.metadata.create_all(bind=engine); print('migration complete')"
      exit 0
    fi
  )
fi

(
  cd "$ROOT_DIR/apps/api"
  python3 -c "from app.core.database import Base, engine; Base.metadata.create_all(bind=engine); print('migration complete')"
)
