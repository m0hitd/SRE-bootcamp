#!/usr/bin/env bash
# Applies the SQL files in migrations/ in filename order.
# Each file runs once. Applied files are recorded in schema_migrations,
# and each file and its record are written in one transaction.
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "error: .env not found. Run 'make env' or copy .env.example to .env." >&2
  exit 1
fi

# Load POSTGRES_USER and POSTGRES_DB from .env.
set -a
# shellcheck disable=SC1091
. ./.env
set +a

psql_exec() {
  docker compose exec -T db psql -X -q -v ON_ERROR_STOP=1 \
    -U "$POSTGRES_USER" -d "$POSTGRES_DB" "$@"
}

psql_exec -c "CREATE TABLE IF NOT EXISTS schema_migrations (
  filename   TEXT PRIMARY KEY,
  applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
);"

shopt -s nullglob
files=(migrations/*.sql)

if [ ${#files[@]} -eq 0 ]; then
  echo "no migration files found in migrations/"
  exit 0
fi

for file in "${files[@]}"; do
  name="$(basename "$file")"
  applied="$(psql_exec -tA -c "SELECT count(*) FROM schema_migrations WHERE filename = '$name';")"

  if [ "$applied" = "1" ]; then
    echo "skip   $name (already applied)"
    continue
  fi

  echo "apply  $name"
  {
    cat "$file"
    printf "\nINSERT INTO schema_migrations (filename) VALUES ('%s');\n" "$name"
  } | psql_exec -1
done

echo "migrations are up to date"