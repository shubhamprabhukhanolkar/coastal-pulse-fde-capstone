#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ "${OS:-}" == Windows_NT ]]; then
  exec powershell.exe -NoProfile -ExecutionPolicy Bypass -File ./start-local.ps1
fi
export PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null; then curl -LsSf https://astral.sh/uv/install.sh | sh; fi
uv python install 3.12
uv run --no-project --python 3.12 python scripts/init_env.py
if ! command -v node >/dev/null; then
  mkdir -p .tools/node
  curl -fsSL https://nodejs.org/dist/v22.13.1/node-v22.13.1-linux-x64.tar.xz | tar -xJ -C .tools/node --strip-components=1
  export PATH="$PWD/.tools/node/bin:$PATH"
fi
if command -v docker >/dev/null && docker info >/dev/null 2>&1; then
  docker compose up -d --wait postgres
else
  echo 'Docker unavailable: starting a user-owned PostgreSQL 16 cluster.'
  if ! command -v initdb >/dev/null; then export PATH="/usr/lib/postgresql/16/bin:$PATH"; fi
  if ! command -v initdb >/dev/null; then echo 'PostgreSQL 16 binaries required on this OS; Windows bootstrap is fully automated.'; exit 1; fi
  mkdir -p .runtime
  if [[ ! -f .runtime/pgdata/PG_VERSION ]]; then
    printf '%s' coastal_dev_pw > .runtime/pg-password
    initdb -D .runtime/pgdata -U coastal --pwfile=.runtime/pg-password -A scram-sha-256
    rm .runtime/pg-password
  fi
  pg_ctl -D .runtime/pgdata status >/dev/null 2>&1 || pg_ctl -D .runtime/pgdata -l "$PWD/.runtime/postgres.log" -o '-h 127.0.0.1 -p 5432' -w start
  export PGPASSWORD=coastal_dev_pw
  [[ "$(psql -h 127.0.0.1 -U coastal -d postgres -tAc "select 1 from pg_database where datname='coastal_pulse'")" == 1 ]] || createdb -h 127.0.0.1 -U coastal coastal_pulse
  unset PGPASSWORD
fi
cd backend
uv sync --frozen
uv run alembic upgrade head
uv run python -m app.seed
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 &
backend_pid=$!
cd ../frontend
npm ci
npm run dev &
frontend_pid=$!
trap 'kill "$backend_pid" "$frontend_pid" 2>/dev/null || true' EXIT INT TERM
echo 'Coastal Pulse: http://localhost:5173 | API http://localhost:8000/docs'
wait
