#!/usr/bin/env bash
set -euo pipefail
target=restore_$$
db() { docker compose exec -T db "$@"; }
db createdb -U postgres "$target"
trap 'db dropdb -U postgres "$target"' EXIT
db pg_restore -U postgres -e -d "$target" < "${1:?pass a dump file}"
db psql -U postgres -d "$target" -c 'SELECT * FROM visits'
