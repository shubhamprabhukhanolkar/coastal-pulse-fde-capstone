#!/usr/bin/env bash
set -euo pipefail

PG_BIN="/usr/lib/postgresql/16/bin"
PG_DATA="/var/lib/postgresql/16/coastal"
PG_PASS_FILE="/var/lib/postgresql/16/.pg_pass"

# Start embedded PostgreSQL 16 when pointing at localhost/127.0.0.1 or unset
if [[ "${DATABASE_URL:-}" == *"127.0.0.1"* ]] || [[ "${DATABASE_URL:-}" == *"localhost"* ]] || [[ -z "${DATABASE_URL:-}" ]]; then
  mkdir -p "$PG_DATA" /var/run/postgresql
  chown -R postgres:postgres "$PG_DATA" /var/run/postgresql

  if [[ ! -f "$PG_PASS_FILE" ]]; then
    python3 -c "import secrets; print(secrets.token_hex(24), end='')" > "$PG_PASS_FILE"
    chmod 600 "$PG_PASS_FILE"
  fi
  PG_PASS="${LOCAL_PG_PASSWORD:-$(cat "$PG_PASS_FILE")}"

  if [[ ! -s "$PG_DATA/PG_VERSION" ]]; then
    gosu postgres "$PG_BIN/initdb" -D "$PG_DATA" --encoding=UTF8 --locale=C.UTF-8 --auth-local=peer --auth-host=scram-sha-256 >/dev/null
    {
      echo "listen_addresses = '127.0.0.1'"
      echo "port = 5432"
      echo "max_connections = 50"
    } >> "$PG_DATA/postgresql.conf"
  fi

  gosu postgres "$PG_BIN/pg_ctl" -D "$PG_DATA" -l /tmp/postgres.log -w start

  gosu postgres psql -v ON_ERROR_STOP=1 --dbname postgres <<SQL
DO \$\$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'coastal') THEN
    CREATE ROLE coastal WITH LOGIN PASSWORD '${PG_PASS}';
  ELSE
    ALTER ROLE coastal WITH PASSWORD '${PG_PASS}';
  END IF;
END
\$\$;
SQL
  if ! gosu postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='coastal_pulse'" | grep -q 1; then
    gosu postgres createdb -O coastal coastal_pulse
  fi

  export DATABASE_URL="${DATABASE_URL:-postgresql+asyncpg://coastal:${PG_PASS}@127.0.0.1:5432/coastal_pulse}"
  export SYNC_DATABASE_URL="${SYNC_DATABASE_URL:-postgresql+psycopg://coastal:${PG_PASS}@127.0.0.1:5432/coastal_pulse}"
fi

cd /app/backend
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m app.seed

exec .venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8080}"
