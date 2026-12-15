#!/usr/bin/env bash
set -euo pipefail
image=${1:?pass image:tag}
docker pull "$image"
old=$(docker inspect -f '{{.Config.Image}}' "$(docker compose ps -q app)")
switch_image() {
  sed -i '/^APP_IMAGE=/d' .env
  echo "APP_IMAGE=$1" >> .env
  docker compose up -d --no-build --no-deps app || return 1
  sleep 6
  curl -fsS --retry 8 --retry-all-errors --retry-delay 2 http://127.0.0.1:8080/health
}
if ! switch_image "$image"; then
  echo "Rolling back to $old"
  switch_image "$old"
  exit 1
fi
