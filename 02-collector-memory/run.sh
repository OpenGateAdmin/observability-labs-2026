#!/bin/bash
# Collector memory test: 200 MB container, backend down, 60 batches x 3,000 spans (big.json).
# The exact commands of the December 2026 run were not saved. This script rebuilds the setup
# described in results.md. Usage: bash run.sh [config]   (default: all four configs)
export MSYS_NO_PATHCONV=1; W="$(pwd -W 2>/dev/null || pwd)"
C=otel/opentelemetry-collector-contrib:0.159.0
docker network create fixlab >/dev/null 2>&1 || true   # no "backend" container exists, so the export target is down
for f in ${1:-oom-bad oom-pct-1s oom-pct oom-good}; do
  echo "== $f"
  docker rm -f mem >/dev/null 2>&1
  docker run -d --name mem --network fixlab --memory 200m --memory-swap 200m \
    -v "$W/$f.yaml:/etc/otelcol-contrib/config.yaml" $C >/dev/null; sleep 4
  docker run --rm --network fixlab -v "$W:/d" --entrypoint sh curlimages/curl:latest -c \
    'ok=0; no=0; for i in $(seq 1 60); do c=$(curl -s -o /dev/null -w "%{http_code}" -m 20 -H "Content-Type: application/json" --data-binary @/d/big.json http://mem:4318/v1/traces); case $c in 200) ok=$((ok+1));; *) no=$((no+1));; esac; done; echo "batches accepted $ok, refused or failed $no"'
  sleep 2
  docker inspect mem --format 'status={{.State.Status}} OOMKilled={{.State.OOMKilled}} exit={{.State.ExitCode}}'
  docker rm -f mem >/dev/null 2>&1
done
