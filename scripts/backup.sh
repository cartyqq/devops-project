#!/usr/bin/env bash
set -euo pipefail
umask 077
mkdir -p backups
file=backups/$(date -u +%Y%m%dT%H%M%SZ).dump
docker compose exec -T db pg_dump -U postgres -Fc postgres > "$file.part"
mv "$file.part" "$file"
echo "$file"
